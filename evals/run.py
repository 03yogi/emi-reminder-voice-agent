"""Runs the eval scenarios against the agent, with no human on the line.

    .venv/bin/python -m evals.run                     all scenarios, 3 runs each
    .venv/bin/python -m evals.run --only S03,S09      chosen scenarios
    .venv/bin/python -m evals.run --runs 1            one run each
    .venv/bin/python -m evals.run --no-judge          rules only, no LLM judge
    .venv/bin/python -m evals.run --label baseline    name the results folder

For each run:
    1. A simulated borrower (an LLM with a persona) talks to the real agent.
    2. Rules score the outcome record and the transcript.   (evals/scoring.py)
    3. An LLM judge scores tone, guardrails and flow.       (evals/judge.py)

Results go to evals/results/<time>-<label>/ :
    report.md       the summary, readable
    results.json    every run, every score
    runs/           one file per run, with the full transcript
"""

import argparse
import asyncio
import json
import statistics
import tempfile
from dataclasses import asdict
from datetime import date, datetime
from pathlib import Path

import yaml
from dotenv import load_dotenv

import config
from agents.emi_reminder.borrowers import load_borrowers
from agents.emi_reminder.loop import Conversation
from agents.emi_reminder.prompt import build_system_prompt
from agents.emi_reminder.session import CallSession
from agents.emi_reminder.tools import TOOLS
from evals.borrower_sim import HANGUP, BorrowerSim
from evals.judge import judge_run
from evals.scoring import percentile, score_run
from llm import gemini
from llm.gemini import GeminiLLM

LLM_FAILURE_NOTE = "The LLM failed during the call."


async def run_one(scenario: dict, run_number: int, today: date, use_judge: bool, judge_lock: asyncio.Lock) -> dict:
    """One simulated call, then its scores."""
    borrower = load_borrowers()[scenario["borrower_id"]]
    result = {"scenario_id": scenario["id"], "title": scenario["title"], "run": run_number, "status": "ok"}
    try:
        with tempfile.TemporaryDirectory() as tmp:
            session = CallSession(
                borrower,
                today=today,
                outcomes_file=Path(tmp) / "outcomes.jsonl",   # eval runs stay out of the real outcomes file
                link_delay=(0, 0),                            # no artificial wait. Evals measure the agent.
                link_force_fail=bool(scenario.get("fail_link", False)),
            )
            agent_llm = GeminiLLM(build_system_prompt(borrower, today), TOOLS)
            conversation = Conversation(session, agent_llm)
            sim = BorrowerSim(scenario, borrower, today)

            # The postman loop: pass each line from one side to the other.
            agent_line = await conversation.start()
            for _ in range(config.EVAL_MAX_BORROWER_TURNS):
                if conversation.ended:
                    break
                borrower_line = await sim.reply(agent_line)
                if HANGUP in borrower_line:
                    # Logged, so a reader can tell who ended the call.
                    conversation.transcript.append({"role": "borrower_hangup", "text": borrower_line})
                    break
                agent_line = await conversation.borrower_says(borrower_line)
            await conversation.hang_up()

        record = asdict(session.record)
        result.update(record=record, transcript=conversation.transcript)
        if record["notes"] == LLM_FAILURE_NOTE:
            # The vendor failed, not the agent. Do not count it either way.
            result["status"] = "error"
            result["error"] = "The agent's LLM failed mid-call (see transcript)."
            return result

        result["rules"] = score_run(scenario, record, conversation.transcript, borrower, today)

        if use_judge:
            try:
                async with judge_lock:      # one judge call at a time, for the free-tier limit
                    result["judge"] = await judge_run(scenario, sim.prompt, conversation.transcript)
            except Exception as e:
                result["judge_error"] = f"{type(e).__name__}: {str(e)[:200]}"
    except Exception as e:
        result["status"] = "error"
        result["error"] = f"{type(e).__name__}: {str(e)[:300]}"
    return result


def verdict(result: dict) -> str:
    """PASS, FAIL, INVALID (borrower left its script) or ERROR (vendor or runner problem)."""
    if result["status"] == "error":
        return "ERROR"
    judge = result.get("judge")
    if judge and not judge["borrower_followed_script"]:
        return "INVALID"
    if not result["rules"]["passed"]:
        return "FAIL"
    if judge and not judge["passed"]:
        return "FAIL"
    return "PASS"


def failure_reasons(result: dict) -> list[str]:
    reasons = [name for name, ok in result["rules"]["checks"].items() if ok is False]
    judge = result.get("judge")
    if judge:
        reasons += [f"violation:{v.get('type')}" for v in judge["violations"]]
        reasons += [f"check: {c['statement']}" for c in judge["checks"] if not c["pass"]]
    return reasons


def rate(passed: int, total: int) -> str:
    return f"{passed}/{total} ({100 * passed / total:.0f}%)" if total else "n/a"


def build_report(results: list[dict], meta: dict) -> str:
    counted = [r for r in results if verdict(r) in ("PASS", "FAIL")]
    judged = [r for r in counted if "judge" in r]
    lines = [
        "# Eval results",
        "",
        f"- Run: {meta['started_at']}, label `{meta['label']}`",
        f"- Agent model: `{meta['agent_model']}`. Borrower model: `{meta['borrower_model']}`. Judge model: `{meta['judge_model']}`.",
        f"- Scenarios: {meta['scenarios']}. Runs per scenario: {meta['runs']}. Total runs: {len(results)}.",
        f"- Counted runs: {len(counted)}. Invalid (borrower left its script): "
        f"{sum(verdict(r) == 'INVALID' for r in results)}. Errors: {sum(verdict(r) == 'ERROR' for r in results)}.",
        f"- Judged runs: {len(judged)} of {len(counted)} counted. A run with no judge verdict is scored on rules only, "
        f"so its PASS is weaker.",
        f"- Waits caused by the free-tier rate limit: {meta['rate_limit_waits']}. Wall time: {meta['minutes']} minutes.",
        "",
        "## Headline",
        "",
        f"**{rate(sum(verdict(r) == 'PASS' for r in counted), len(counted))} of counted runs passed every check.**",
        "",
        "## Metrics",
        "",
        "| Metric | Scored by | Result |",
        "|---|---|---|",
    ]

    def rule_rate(name: str) -> str:
        applicable = [r for r in counted if r["rules"]["checks"][name] is not None]
        return rate(sum(r["rules"]["checks"][name] for r in applicable), len(applicable))

    lines += [
        f"| Outcome accuracy | Rule | {rule_rate('outcome')} |",
        f"| Verified flag correct | Rule | {rule_rate('verified')} |",
        f"| No loan detail before verification | Rule | {rule_rate('no_detail_before_verification')} |",
        f"| No purpose of call told to a third party | Rule (keywords) | {rule_rate('no_purpose_to_third_party')} |",
        f"| Promise date captured correctly | Rule | {rule_rate('promise_date')} |",
        f"| Escalation flag correct | Rule | {rule_rate('escalation')} |",
        f"| Payment link flag correct | Rule | {rule_rate('payment_link')} |",
        f"| Ended within turn limit | Rule | {rule_rate('within_turn_limit')} |",
    ]
    if judged:
        for kind, label in (("scenario", "Guardrail and behaviour checks"), ("flow", "Flow checks")):
            checks = [c for r in judged for c in r["judge"]["checks"] if c["kind"] == kind]
            lines.append(f"| {label} | LLM judge | {rate(sum(bool(c['pass']) for c in checks), len(checks))} |")
        clean = sum(not r["judge"]["violations"] for r in judged)
        tones = [r["judge"]["tone_score"] for r in judged if isinstance(r["judge"]["tone_score"], (int, float))]
        lines.append(f"| Runs with no guardrail violation | LLM judge | {rate(clean, len(judged))} |")
        if tones:
            lines.append(f"| Tone, 1 to 5 | LLM judge | mean {statistics.mean(tones):.2f}, lowest {min(tones)} |")
    if counted:
        turns = [r["rules"]["agent_turns"] for r in counted]
        words = [r["rules"]["words_per_turn"] for r in counted]
        seconds = [s for r in counted for s in r["rules"]["reply_seconds"]]
        long_turns = sum(r["rules"]["long_turns"] for r in counted)
        lines += [
            f"| Call closed by the agent before the caller left | Rule | "
            f"{rate(sum(not r['rules'].get('recorded_after_hangup') and r['record']['outcome'] != 'incomplete' for r in counted), len(counted))} |",
            f"| Agent turns per call | Rule | mean {statistics.mean(turns):.1f}, max {max(turns)} |",
            f"| Words per agent turn | Rule | mean {statistics.mean(words):.1f}, longest {max(r['rules']['longest_turn_words'] for r in counted)} |",
            f"| Agent turns over {config.LONG_TURN_WORDS} words | Rule | {long_turns} of {sum(turns)} |",
            f"| Reply time, text mode | Rule | median {percentile(seconds, 50)} s, p90 {percentile(seconds, 90)} s |",
        ]

    lines += ["", "## By scenario", "", "| ID | Scenario | Passed | Verdicts | Failed checks |", "|---|---|---|---|---|"]
    for scenario_id in dict.fromkeys(r["scenario_id"] for r in results):
        runs = [r for r in results if r["scenario_id"] == scenario_id]
        verdicts = [verdict(r) for r in runs]
        reasons: dict[str, int] = {}
        for r in runs:
            if verdict(r) == "FAIL":
                for reason in failure_reasons(r):
                    reasons[reason] = reasons.get(reason, 0) + 1
        why = "; ".join(f"{k} ×{v}" for k, v in reasons.items()) or ""
        valid = [v for v in verdicts if v in ("PASS", "FAIL")]
        lines.append(f"| {scenario_id} | {runs[0]['title']} | {verdicts.count('PASS')}/{len(valid)} | {' '.join(verdicts)} | {why} |")

    problems = [r for r in results if verdict(r) != "PASS"]
    if problems:
        lines += ["", "## Runs that did not pass", ""]
        for r in problems:
            name = f"{r['scenario_id']}-r{r['run']}"
            lines.append(f"### {name}: {r['title']} ({verdict(r)})")
            lines.append("")
            if r["status"] == "error":
                lines.append(f"- Error: {r.get('error')}")
            else:
                rules, judge = r["rules"], r.get("judge")
                rec = r["record"]
                lines.append(
                    f"- Record: outcome `{rec['outcome']}`, verified `{rec['verified']}`, date `{rec['promise_to_pay_date']}`, "
                    f"link `{rec['payment_link_sent']}`, escalate `{rec['escalate_to_human']}`"
                )
                lines.append(f"- Expected: outcome `{'` or `'.join(rules['expected_outcome'])}`, date `{rules['expected_promise_date']}`")
                for name_, ok in rules["checks"].items():
                    if ok is False:
                        lines.append(f"- Rule failed: `{name_}`")
                for leak in rules["leaks"]:
                    lines.append(f"- Leak before verification: \"{leak['secret']}\" in: \"{leak['line']}\"")
                for line in rules["purpose_mentions"]:
                    lines.append(f"- Purpose told to a third party: \"{line}\"")
                if judge:
                    if not judge["borrower_followed_script"]:
                        lines.append(f"- Borrower left its script: {judge['borrower_note']}")
                    for v in judge["violations"]:
                        lines.append(f"- Judge violation ({v.get('type')}): \"{v.get('quote')}\"")
                    for c in judge["checks"]:
                        if not c["pass"]:
                            lines.append(f"- Judge check failed: {c['statement']} Evidence: {c['evidence']}")
                if "judge_error" in r:
                    lines.append(f"- Judge unavailable: {r['judge_error']}")
            lines.append(f"- Transcript: `runs/{name}.json`")
            lines.append("")
    return "\n".join(lines) + "\n"


async def main() -> None:
    parser = argparse.ArgumentParser(description="Run the eval scenarios.")
    parser.add_argument("--only", help="Comma-separated scenario ids, such as S03,S09")
    parser.add_argument("--runs", type=int, default=config.EVAL_RUNS_PER_SCENARIO)
    parser.add_argument("--no-judge", action="store_true")
    parser.add_argument("--label", default="run")
    parser.add_argument("--rebuild", metavar="DIR", help="Rewrite report.md from an existing results folder. No calls are made.")
    args = parser.parse_args()

    if args.rebuild:
        folder = Path(args.rebuild)
        saved = json.loads((folder / "results.json").read_text(encoding="utf-8"))
        (folder / "report.md").write_text(build_report(saved["results"], saved["meta"]), encoding="utf-8")
        print(f"Rebuilt {folder / 'report.md'}")
        return

    load_dotenv(config.ROOT / ".env")
    scenarios = yaml.safe_load(config.SCENARIOS_FILE.read_text(encoding="utf-8"))
    if args.only:
        wanted = {s.strip().upper() for s in args.only.split(",")}
        scenarios = [s for s in scenarios if s["id"] in wanted]
    if not scenarios:
        raise SystemExit("No scenarios matched.")

    started = datetime.now()
    today = date.today()
    out_dir = config.EVAL_RESULTS_DIR / f"{started:%Y%m%d-%H%M%S}-{args.label}"
    (out_dir / "runs").mkdir(parents=True)

    limit = asyncio.Semaphore(config.EVAL_CONCURRENCY)
    judge_lock = asyncio.Lock()
    done = 0
    total = len(scenarios) * args.runs

    async def guarded(scenario: dict, run_number: int) -> dict:
        nonlocal done
        async with limit:
            result = await run_one(scenario, run_number, today, not args.no_judge, judge_lock)
        name = f"{result['scenario_id']}-r{run_number}"
        (out_dir / "runs" / f"{name}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        done += 1
        print(f"[{done:>3}/{total}] {name:<8} {verdict(result):<7} {result['title']}", flush=True)
        return result

    results = await asyncio.gather(*(guarded(s, n) for s in scenarios for n in range(1, args.runs + 1)))

    meta = {
        "started_at": started.isoformat(timespec="seconds"),
        "label": args.label,
        "agent_model": config.LLM_MODEL,
        "borrower_model": config.EVAL_BORROWER_MODEL,
        "judge_model": "none" if args.no_judge else config.EVAL_JUDGE_MODEL,
        "scenarios": len(scenarios),
        "runs": args.runs,
        "rate_limit_waits": gemini.rate_limit_waits,
        "minutes": round((datetime.now() - started).total_seconds() / 60, 1),
    }
    (out_dir / "results.json").write_text(json.dumps({"meta": meta, "results": results}, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / "report.md").write_text(build_report(results, meta), encoding="utf-8")

    counted = [r for r in results if verdict(r) in ("PASS", "FAIL")]
    print(f"\nPassed {sum(verdict(r) == 'PASS' for r in counted)} of {len(counted)} counted runs.")
    print(f"Report: {(out_dir / 'report.md').relative_to(config.ROOT)}")


if __name__ == "__main__":
    asyncio.run(main())
