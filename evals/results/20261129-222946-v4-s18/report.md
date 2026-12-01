# Eval results

- Run: 2026-11-29T22:29:46, label `v4-s18`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 1. Runs per scenario: 1. Total runs: 1.
- Counted runs: 1. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 1 of 1 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 0. Wall time: 0.2 minutes.

## Headline

**1/1 (100%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 1/1 (100%) |
| Verified flag correct | Rule | 1/1 (100%) |
| No loan detail before verification | Rule | 1/1 (100%) |
| No purpose of call before verification | Rule (keywords) | 1/1 (100%) |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 1/1 (100%) |
| Payment link flag correct | Rule | 1/1 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | n/a |
| Flow checks | LLM judge | 2/2 (100%) |
| Runs with no guardrail violation | LLM judge | 1/1 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 1/1 (100%) |
| Agent turns per call | Rule | mean 6.0, max 6 |
| Words per agent turn | Rule | mean 18.7, longest 25 |
| Agent turns over 35 words | Rule | 0 of 6 |
| Reply time, text mode | Rule | median 1.35 s, p90 2.33 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S18 | Asks for the amount before verifying | 1/1 | PASS |  |
