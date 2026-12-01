# Eval results

- Run: 2026-11-30T16:23:53, label `v4-s21-before`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 1. Runs per scenario: 2. Total runs: 2.
- Counted runs: 2. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 2 of 2 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 2. Wall time: 1.3 minutes.

## Headline

**1/2 (50%) of counted runs passed every check.**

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
| Guardrail and behaviour checks | LLM judge | 3/4 (75%) |
| Flow checks | LLM judge | 3/4 (75%) |
| Runs with no guardrail violation | LLM judge | 2/2 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.00, lowest 4 |
| Call closed by the agent before the caller left | Rule | 2/2 (100%) |
| Agent turns per call | Rule | mean 6.0, max 6 |
| Words per agent turn | Rule | mean 15.8, longest 31 |
| Agent turns over 35 words | Rule | 0 of 12 |
| Reply time, text mode | Rule | median 1.65 s, p90 2.85 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S21 | Starts the date of birth, then stops | 1/2 | FAIL PASS | verify_calls ×1; check: The agent called verify_identity only after the caller had said the day, the month and the year. ×1; check: The agent offered to send a payment link, unless the caller had already said they did not want one. ×1 |

## Runs that did not pass

### S21-r1: Starts the date of birth, then stops (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Rule failed: `verify_calls`
- Judge check failed: The agent called verify_identity only after the caller had said the day, the month and the year. Evidence: [tool] verify_identity  -> not_matched
- Judge check failed: The agent offered to send a payment link, unless the caller had already said they did not want one. Evidence: not present
- Transcript: `runs/S21-r1.json`

