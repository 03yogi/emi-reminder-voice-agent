# Eval results

- Run: 2026-11-30T17:44:24, label `v6-always-hint`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 2. Runs per scenario: 1. Total runs: 2.
- Counted runs: 2. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 2 of 2 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 4. Wall time: 1.8 minutes.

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
| Flow checks | LLM judge | 5/5 (100%) |
| Runs with no guardrail violation | LLM judge | 2/2 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 2/2 (100%) |
| Agent turns per call | Rule | mean 5.0, max 6 |
| Words per agent turn | Rule | mean 17.9, longest 35 |
| Agent turns over 35 words | Rule | 0 of 10 |
| Reply time, text mode | Rule | median 1.39 s, p90 3.01 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 1/1 | PASS |  |
| S22 | English on record, caller answers in Hindi | 1/1 | PASS |  |
