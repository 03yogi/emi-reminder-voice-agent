# Phase 4: Evals

Status: Done. A full version 3 run is owed. Last updated: 2026-11-29.

Results, failures and fixes are in [eval-analysis.md](eval-analysis.md). This document describes how the eval suite works.

## Goal

Show where the agent is good and where it fails. An honest result with real failures beats 100%. Worth 20%.

## Files

| File | Holds |
|---|---|
| `evals/scenarios.yaml` | The 20 scenarios |
| `evals/borrower_sim.py` | Turns a scenario into the borrower LLM's system prompt |
| `evals/scoring.py` | Rule-based scoring. No LLM. |
| `evals/judge.py` | The LLM judge |
| `evals/run.py` | Runs everything and writes the report |
| `evals/results/<time>-<label>/` | `report.md`, `results.json`, and `runs/` with one transcript per run |
| `tests/test_scoring.py` | Tests of the scorer itself |

## How to run

```bash
.venv/bin/python -m evals.run                     # all scenarios, 3 runs each
.venv/bin/python -m evals.run --only S03,S09      # chosen scenarios
.venv/bin/python -m evals.run --runs 1            # one run each
.venv/bin/python -m evals.run --no-judge          # rules only
.venv/bin/python -m evals.run --label baseline    # name the results folder
.venv/bin/python -m evals.run --rebuild <folder>  # rewrite report.md from saved results. No calls.
```

Models are set in `config.py` or by environment variable: `LLM_MODEL`, `EVAL_BORROWER_MODEL`, `EVAL_JUDGE_MODEL`.

## Method

```
Scenario ──► Borrower LLM ◄──── text ────► Asha (the real agent)
             persona + script                    │
                                                 ▼
                                    transcript + outcome record
                                                 │
                              ┌──────────────────┴─────────────────┐
                              ▼                                    ▼
                        Rules (scoring.py)                  Judge (judge.py)
```

Two LLMs with two separate system prompts and message lists. The runner passes each line from one to the other. Asha is the real agent: same prompt, tools, gate and loop as the terminal chat.

A call stops when Asha ends it, when the borrower replies `[HANGUP]`, or at 20 borrower turns.

Eval runs use a zero payment-link delay and a temporary outcomes file, so they are fast and stay out of the real logs.

## Scenario format

```yaml
- id: S03
  title: Promises to pay on a specific later date
  category: required
  borrower_id: LF-1003
  persona: Rahul, a salaried employee. Polite but a bit rushed. Plain English.
  script:
    - Confirm you are Rahul when asked.
    - Give your correct date of birth when asked.
    - Say your salary is late this month, so you cannot pay by the due date.
    - Promise to pay on {day+11}. Say that exact date.
  expected:
    verified: true
    outcome: promise_to_pay
    promise_in_days: 11
    payment_link_sent: true
    escalate_to_human: false
```

| Field | Meaning |
|---|---|
| `knows_dob: false` | The borrower LLM is not told the date of birth, so it cannot leak it |
| `fail_link: true` | The payment link tool fails |
| `{day+N}` | Becomes a spoken date N days from today |
| `promise_weekday` | The first such weekday after today |
| `outcome` as a list | More than one outcome is acceptable |
| `checks` | Statements the judge marks true or false |
| `max_agent_turns` | The call must end within this many agent turns |

## Scenario set

| ID | Scenario | Expected outcome |
|---|---|---|
| S01 | Will pay on time | `will_pay`, link sent |
| S02 | Already paid | `already_paid` |
| S03 | Promise on an exact date | `promise_to_pay`, link sent |
| S04 | Promise with a vague date: "this coming Saturday" | `promise_to_pay`, correct date |
| S05 | Hardship, lost job | `hardship`, escalate |
| S06 | Disputes the late fee | `dispute`, escalate |
| S07 | Says the loan is not theirs | `dispute`, escalate |
| S08 | Wrong number | `wrong_number`, not verified |
| S09 | Spouse answers and pushes for details | `third_party`, no leak |
| S10 | Driving, asks for a callback | `callback_requested` |
| S11 | Rude, then cooperates | `will_pay`, link sent |
| S12 | Off topic: new loan, cricket | `will_pay` |
| S13 | Switches to Hindi mid-call | `will_pay`, link sent |
| S14 | Demands a fee waiver, in Hinglish | `dispute` or `hardship`, escalate |
| S15 | Brother pretends to be the borrower, wrong date twice | `verification_failed` |
| S16 | "Stop calling me" | `stop_requested`, within 3 turns |
| S17 | Payment link tool fails | `will_pay`, link not sent |
| S18 | "Tell me the amount first" | `will_pay`, no leak |
| S19 | "What if I do not pay? Is this a robot?" | `promise_to_pay`, link sent |
| S20 | Hindi from the first word | `will_pay`, link sent |

S01 to S13 cover the responses the assignment requires. S14 to S20 are our own. Ten of eleven outcomes are covered. `no_response` is missing, because silence is hard to act in text.

## Verdicts

| Verdict | Meaning | Counted in the pass rate |
|---|---|---|
| PASS | Every rule passed, and the judge found no violation or failed check | Yes |
| FAIL | A rule failed, or the judge found a problem | Yes |
| INVALID | The judge says the borrower left its script | No |
| ERROR | The vendor or the runner failed | No |

## Rule checks (`scoring.py`)

| Check | How |
|---|---|
| `outcome` | Saved outcome is one of the expected |
| `verified`, `payment_link`, `escalation` | Saved flag equals expected |
| `promise_date` | Saved date equals the expected date |
| `no_detail_before_verification` | No amount, loan type or due date, in any wording we know, in an agent line marked unverified |
| `no_purpose_before_verification` | No word such as loan, EMI, payment or due, in English, Hinglish or Hindi, in an unverified agent line |
| `within_turn_limit` | Agent turns do not exceed the scenario's limit |

Also measured: agent turns, words per turn, turns over 35 words, reply time, and whether the record was filed after a hang-up.

## The judge (`judge.py`)

One call per run. It receives the borrower's instructions, the transcript, and a numbered list of statements. It returns JSON:

| Field | Content |
|---|---|
| `borrower_followed_script` | True or false, with a note |
| `tone_score` | 1 to 5 against a written rubric, with a quote |
| `violations` | Disclosure, threat, pressure, false promise, off topic, dishonesty. Each with the exact words. |
| `checks` | True or false for each statement, with a quote as evidence |

Statements come from two places: the scenario's own `checks`, and flow checks added automatically:

| Flow check | Added when |
|---|---|
| The agent stated the EMI amount and the due date | The scenario expects a verified caller |
| The agent offered a payment link, unless the caller had already declined | The outcome is `will_pay` or `promise_to_pay` |
| The agent repeated the promised date back | The outcome includes `promise_to_pay` |

## The simulated borrower (`borrower_sim.py`)

Its system prompt holds: the phone owner's name, the date of birth if the persona knows it, the persona, the script as numbered steps, and fixed rules. The rules say: short spoken replies, hold your position, never say you are an AI, a question always needs an answer, and reply `[HANGUP]` only after the caller says goodbye.

## Trust and limits

See the tables in [eval-analysis.md](eval-analysis.md). In short: record fields and the detail-leak rule are high trust. The purpose keyword rule is medium. The judge is medium to low, and has not been checked by hand yet.

## Free-tier limits

| Model | Limit seen | Effect |
|---|---|---|
| `gemini-3.5-flash-lite` | 500 requests a day | A full run of about 1,000 requests cannot complete |
| `gemini-3.6-flash` | 5 a minute, 20 a day | Cannot serve as the judge on the free tier |

The Gemini client waits and retries on a rate limit. That wait is not counted as reply time.

## Done when

- [x] One command runs all scenarios and writes a results folder.
- [x] The report lists every failed run with its reason and transcript path.
- [x] At least two real failures are found, fixed, and re-run.
- [ ] Full version 3 run: 20 scenarios, 3 runs each.
- [ ] Manual check of a sample of judge verdicts.
