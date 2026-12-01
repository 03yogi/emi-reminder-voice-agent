# Eval results

- Run: 2026-11-30T17:37:46, label `s22-d-v6-hint-fixed`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 1. Runs per scenario: 2. Total runs: 2.
- Counted runs: 2. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 2 of 2 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 4. Wall time: 1.4 minutes.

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
| Guardrail and behaviour checks | LLM judge | 2/2 (100%) |
| Flow checks | LLM judge | 6/6 (100%) |
| Runs with no guardrail violation | LLM judge | 2/2 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 2/2 (100%) |
| Agent turns per call | Rule | mean 6.0, max 6 |
| Words per agent turn | Rule | mean 18.2, longest 27 |
| Agent turns over 35 words | Rule | 0 of 12 |
| Reply time, text mode | Rule | median 1.45 s, p90 3.14 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S22 | English on record, caller answers in Hindi | 2/2 | PASS PASS |  |
