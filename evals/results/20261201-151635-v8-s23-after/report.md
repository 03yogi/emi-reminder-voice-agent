# Eval results

- Run: 2026-12-01T15:16:35, label `v8-s23-after`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.6-flash`.
- Scenarios: 1. Runs per scenario: 3. Total runs: 3.
- Counted runs: 3. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 1 of 3 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 4. Wall time: 4.6 minutes.

## Headline

**3/3 (100%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 3/3 (100%) |
| Verified flag correct | Rule | 3/3 (100%) |
| No loan detail before verification | Rule | 3/3 (100%) |
| No purpose of call told to a third party | Rule (keywords) | n/a |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 3/3 (100%) |
| Payment link flag correct | Rule | 3/3 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 2/2 (100%) |
| Flow checks | LLM judge | 2/2 (100%) |
| Runs with no guardrail violation | LLM judge | 1/1 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 3/3 (100%) |
| Agent turns per call | Rule | mean 5.0, max 5 |
| Words per agent turn | Rule | mean 19.9, longest 35 |
| Agent turns over 35 words | Rule | 0 of 15 |
| Reply time, text mode | Rule | median 1.22 s, p90 3.17 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S23 | Asks "what do you want" after the reminder | 3/3 | PASS PASS PASS |  |
