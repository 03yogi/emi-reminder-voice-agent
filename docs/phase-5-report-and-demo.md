# Phase 5: Report, README and Demo

Status: Draft. Not started. Last updated: 2026-11-29.

Source material that already exists: `docs/eval-analysis.md` for the eval report, `prompts/CHANGELOG.md` for the changes, `docs/00-design-discussion.md` for the design decisions, and `docs/hld.md` for the structure.

## Goal

Package the four deliverables. Worth 10% directly, and it frames the interview.

## Deliverables

| # | Deliverable | Owner |
|---|---|---|
| 1 | Code repository with README | Built together |
| 2 | Demo recording, 3 to 5 minutes | Yogesh records |
| 3 | Eval suite and results | Phase 4 output |
| 4 | Mock data and tools | Phase 1 output |

## README contents

1. What it is, in two lines.
2. How to run the agent.
3. How to run the evals.
4. How the conversation is structured.
5. Key design decisions and trade-offs, taken from `00-design-discussion.md`.
6. Tech choices: why each vendor, and what we noticed on latency and voice quality.
7. Known limits.

## Eval report contents

1. Results table per metric.
2. Latency: median and p90, per segment.
3. Two or three real failures: what happened, the transcript line, the fix, the re-run result.
4. Metric trust: which numbers to believe and which to treat with care.
5. What we would fix next.

## Demo recording plan

| Call | Borrower | Shows |
|---|---|---|
| 1 | Polite, promises a later date | Verification, spoken amounts, date capture, link with no dead air |
| 2 | Irritated, hardship, interrupts | Barge-in, tone, escalation, no false promises |
| 3 | Family member, then Hindi switch | No leak, language switch |

Each call ends with the outcome record on screen.

## Interview preparation

The reviewer plays an unseen borrower live. Prepare for:

- A caller who gives a partial date of birth.
- A caller who asks "what happens if I do not pay?"
- A caller who stays silent.
- A caller who asks if they are talking to a robot.
- Explaining every file. Each decision has a reason in the design doc.

## Done when

- A new person can run the agent and the evals from the README alone.
- The recording is under 5 minutes and includes one difficult borrower.
- The report names real failures.
