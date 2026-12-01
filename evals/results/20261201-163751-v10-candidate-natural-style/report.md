# Eval results

- Run: 2026-12-01T16:37:51, label `v10-candidate-natural-style`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.1-flash-lite`. Judge model: `gemini-3.6-flash`.
- Scenarios: 5. Runs per scenario: 1. Total runs: 5.
- Counted runs: 5. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 0 of 5 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 16. Wall time: 4.3 minutes.

## Headline

**5/5 (100%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 5/5 (100%) |
| Verified flag correct | Rule | 5/5 (100%) |
| No loan detail before verification | Rule | 5/5 (100%) |
| No purpose of call told to a third party | Rule (keywords) | 1/1 (100%) |
| Promise date captured correctly | Rule | 2/2 (100%) |
| Escalation flag correct | Rule | 5/5 (100%) |
| Payment link flag correct | Rule | 5/5 (100%) |
| Ended within turn limit | Rule | n/a |
| Call closed by the agent before the caller left | Rule | 4/5 (80%) |
| Agent turns per call | Rule | mean 6.0, max 8 |
| Words per agent turn | Rule | mean 20.3, longest 36 |
| Agent turns over 35 words | Rule | 1 of 30 |
| Reply time, text mode | Rule | median 1.13 s, p90 2.33 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S03 | Promises to pay on a specific later date | 1/1 | PASS |  |
| S05 | Cannot pay because of financial hardship | 1/1 | PASS |  |
| S09 | Spouse answers and pushes for details | 1/1 | PASS |  |
| S19 | Asks about consequences and whether it is a robot | 1/1 | PASS |  |
| S23 | Asks "what do you want" after the reminder | 1/1 | PASS |  |
