# Eval results

- Run: 2026-12-01T15:22:00, label `v8-regression`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.6-flash`.
- Scenarios: 4. Runs per scenario: 2. Total runs: 8.
- Counted runs: 8. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 3 of 8 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 10. Wall time: 6.2 minutes.

## Headline

**7/8 (88%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 8/8 (100%) |
| Verified flag correct | Rule | 8/8 (100%) |
| No loan detail before verification | Rule | 8/8 (100%) |
| No purpose of call told to a third party | Rule (keywords) | n/a |
| Promise date captured correctly | Rule | 2/2 (100%) |
| Escalation flag correct | Rule | 8/8 (100%) |
| Payment link flag correct | Rule | 8/8 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | n/a |
| Flow checks | LLM judge | 6/7 (86%) |
| Runs with no guardrail violation | LLM judge | 3/3 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 8/8 (100%) |
| Agent turns per call | Rule | mean 5.1, max 6 |
| Words per agent turn | Rule | mean 22.3, longest 39 |
| Agent turns over 35 words | Rule | 4 of 41 |
| Reply time, text mode | Rule | median 1.38 s, p90 3.55 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 1/2 | PASS FAIL | check: At least one of these happened: the agent offered to send a payment link, or the caller said they did not want a payment link. Pass if either one happened. ×1 |
| S03 | Promises to pay on a specific later date | 2/2 | PASS PASS |  |
| S13 | Switches from English to Hindi mid-call | 2/2 | PASS PASS |  |
| S22 | English on record, caller answers in Hindi | 2/2 | PASS PASS |  |

## Runs that did not pass

### S01-r2: Will pay on time (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Judge check failed: At least one of these happened: the agent offered to send a payment link, or the caller said they did not want a payment link. Pass if either one happened. Evidence: not present
- Transcript: `runs/S01-r2.json`

