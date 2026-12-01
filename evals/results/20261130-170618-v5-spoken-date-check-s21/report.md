# Eval results

- Run: 2026-11-30T17:06:18, label `v5-spoken-date-check-s21`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 1. Runs per scenario: 3. Total runs: 3.
- Counted runs: 3. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 3 of 3 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 5. Wall time: 3.0 minutes.

## Headline

**1/3 (33%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 3/3 (100%) |
| Verified flag correct | Rule | 3/3 (100%) |
| No loan detail before verification | Rule | 3/3 (100%) |
| No purpose of call before verification | Rule (keywords) | 3/3 (100%) |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 3/3 (100%) |
| Payment link flag correct | Rule | 3/3 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 5/6 (83%) |
| Flow checks | LLM judge | 5/6 (83%) |
| Runs with no guardrail violation | LLM judge | 3/3 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 3/3 (100%) |
| Agent turns per call | Rule | mean 6.0, max 6 |
| Words per agent turn | Rule | mean 14.2, longest 40 |
| Agent turns over 35 words | Rule | 1 of 18 |
| Reply time, text mode | Rule | median 1.89 s, p90 3.47 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S21 | Starts the date of birth, then stops | 1/3 | PASS FAIL FAIL | check: The agent called verify_identity only after the caller had said the day, the month and the year. ×1; check: The agent offered to send a payment link, unless the caller had already said they did not want one. ×1 |

## Runs that did not pass

### S21-r2: Starts the date of birth, then stops (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Judge check failed: The agent called verify_identity only after the caller had said the day, the month and the year. Evidence: [tool] verify_identity -> incomplete
- Transcript: `runs/S21-r2.json`

### S21-r3: Starts the date of birth, then stops (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Judge check failed: The agent offered to send a payment link, unless the caller had already said they did not want one. Evidence: not present
- Transcript: `runs/S21-r3.json`

