# Lumen Finance EMI Reminder Voice Agent: Docs

All design, phase and analysis documents live here. Last updated: 2026-11-30.

## Where the project stands

| Part | Status |
|---|---|
| Mock data and tools | Done |
| Agent (prompt version 10, turn loop, terminal chat) | Done |
| Unit tests | 120 passing |
| Eval suite: 23 scenarios, runner, rules, judge | Done |
| Voice layer (Pipecat, Deepgram, Gemini, ElevenLabs) | Done. Nine live calls made. |
| Language following, English and Hinglish | Done, enforced in code |
| Project README | Done, at the repository root |
| Final eval report | `eval-report.md` |
| Demo recording | Owed |

## Documents

| Doc | Covers | Status |
|---|---|---|
| [00-design-discussion.md](00-design-discussion.md) | Every decision, the reasons, open questions | Current |
| [hld.md](hld.md) | The whole system in one picture: parts, data flow, where state lives | Current |
| [phase-1-data-and-tools.md](phase-1-data-and-tools.md) | Mock borrowers, the three tools, the outcome record | Done |
| [phase-2-agent-core.md](phase-2-agent-core.md) | Call flow, gate, prompt, turn loop, terminal chat | Done in text |
| [phase-3-voice-loop.md](phase-3-voice-loop.md) | Pipecat pipeline, barge-in, turn-taking, latency, findings from live calls | Done |
| [phase-4-evals.md](phase-4-evals.md) | Scenarios, simulated borrower, scoring, judge, how to run | Done. More runs owed. |
| [eval-analysis.md](eval-analysis.md) | Every eval run, each failure with evidence, each fix, what is open | Living record |
| [eval-report.md](eval-report.md) | The final report: results, three failures, metric trust, next steps | Final |
| [phase-5-report-and-demo.md](phase-5-report-and-demo.md) | README, final report, demo recording | Draft |
| [phase-6-stretch.md](phase-6-stretch.md) | Stretch goals | Out of scope, except basic Hindi |

## How to run what exists

```bash
.venv/bin/python -m unittest discover -s tests      # 120 unit tests. No API key needed.
.venv/bin/python chat.py                            # talk to Asha in text, as Rahul
.venv/bin/python chat.py --list                     # the eight borrowers
.venv/bin/python chat.py LF-1004                    # another borrower
.venv/bin/python chat.py LF-1003 --fail-link        # make the payment link fail
.venv/bin/python -m evals.run                       # all 20 scenarios, 3 runs each
.venv/bin/python -m evals.run --only S03,S09 --runs 1
.venv/bin/python bot.py                             # voice call. Then open http://localhost:7860/client
BORROWER_ID=LF-1004 .venv/bin/python bot.py         # voice call to another borrower
```

Keys go in `.env`: `GEMINI_API_KEY` for everything, plus `DEEPGRAM_API_KEY` and `ELEVENLABS_API_KEY` for voice. See `.env.example`.

## Build order

1. Phase 1: data and tools. Done.
2. Phase 2: agent in text. Done.
3. Phase 4: evals, then fixes. Done, with a full re-run owed.
4. Phase 3: voice layer, then tuning and basic Hindi. Next.
5. Phase 5: README, report, demo.

## Learning progress

| Lessons | Topic | Status |
|---|---|---|
| 1 to 6 | Pipeline, streaming, VAD, endpointing, barge-in, latency | Done |
| 7 to 9 | System prompt, conversation history, tool calling | Done |
| 10 to 12 | Prompting for voice, guardrails in code, structured output | Done |
| 13 to 14 | Simulated borrower, scoring methods | Done |
| Session A | High-level design | Done. See `hld.md`. |
| Session B | Pipecat in depth | Done. See `phase-3-voice-loop.md`. |
| Session C | Model selection for STT and TTS | Open |
| Session F | Tuning by ear, Hindi in voice | Open |

## Rules for this project

- Independent project. No code or files from any employer. Concepts and design ideas only.
- Learn, then implement. We discuss each concept before any code.
- Docs first. Ask before writing or changing docs.
- Every file must be explainable in the interview.
- Narrow and natural beats broad and robotic.

## Assignment weights

| Area | Weight |
|---|---|
| Conversation quality and naturalness | 55% |
| Eval design and honesty of findings | 20% |
| Edge cases and guardrails | 15% |
| Clarity of explanation and design reasoning | 10% |
