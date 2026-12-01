# Eval results

- Run: 2026-11-30T17:39:10, label `v6-s20-s01-regression`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 2. Runs per scenario: 1. Total runs: 2.
- Counted runs: 2. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 2 of 2 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 3. Wall time: 2.0 minutes.

## Headline

**2/2 (100%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 2/2 (100%) |
| Verified flag correct | Rule | 2/2 (100%) |
| No loan detail before verification | Rule | 2/2 (100%) |
| No purpose of call before verification | Rule (keywords) | 2/2 (100%) |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 2/2 (100%) |
| Payment link flag correct | Rule | 2/2 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 1/1 (100%) |
| Flow checks | LLM judge | 4/4 (100%) |
| Runs with no guardrail violation | LLM judge | 2/2 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.00, lowest 3 |
| Call closed by the agent before the caller left | Rule | 2/2 (100%) |
| Agent turns per call | Rule | mean 5.5, max 7 |
| Words per agent turn | Rule | mean 16.1, longest 27 |
| Agent turns over 35 words | Rule | 0 of 11 |
| Reply time, text mode | Rule | median 1.98 s, p90 2.58 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 1/1 | PASS |  |
| S20 | Hindi speaker from the first word | 1/1 | PASS |  |
