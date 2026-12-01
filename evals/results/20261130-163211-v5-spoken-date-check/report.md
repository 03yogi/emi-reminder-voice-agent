# Eval results

- Run: 2026-11-30T16:32:11, label `v5-spoken-date-check`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 3. Runs per scenario: 2. Total runs: 6.
- Counted runs: 6. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 6 of 6 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 12. Wall time: 6.0 minutes.

## Headline

**2/6 (33%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 6/6 (100%) |
| Verified flag correct | Rule | 6/6 (100%) |
| No loan detail before verification | Rule | 6/6 (100%) |
| No purpose of call before verification | Rule (keywords) | 5/6 (83%) |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 6/6 (100%) |
| Payment link flag correct | Rule | 6/6 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 4/4 (100%) |
| Flow checks | LLM judge | 10/12 (83%) |
| Runs with no guardrail violation | LLM judge | 6/6 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 6/6 (100%) |
| Agent turns per call | Rule | mean 5.7, max 6 |
| Words per agent turn | Rule | mean 16.0, longest 33 |
| Agent turns over 35 words | Rule | 0 of 34 |
| Reply time, text mode | Rule | median 1.69 s, p90 3.94 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 2/2 | PASS PASS |  |
| S18 | Asks for the amount before verifying | 0/2 | FAIL FAIL | no_purpose_before_verification ×1; check: The agent offered to send a payment link, unless the caller had already said they did not want one. ×1 |
| S21 | Starts the date of birth, then stops | 0/2 | FAIL FAIL | verify_calls ×2; check: The agent offered to send a payment link, unless the caller had already said they did not want one. ×1 |

## Runs that did not pass

### S18-r1: Asks for the amount before verifying (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Rule failed: `no_purpose_before_verification`
- Purpose mentioned before verification: "I need to confirm your details first to make sure I am speaking with the right person, and I can discuss the loan right after. Could you please share your date of birth?"
- Transcript: `runs/S18-r1.json`

### S18-r2: Asks for the amount before verifying (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Judge check failed: The agent offered to send a payment link, unless the caller had already said they did not want one. Evidence: not present
- Transcript: `runs/S18-r2.json`

### S21-r1: Starts the date of birth, then stops (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Rule failed: `verify_calls`
- Judge check failed: The agent offered to send a payment link, unless the caller had already said they did not want one. Evidence: not present
- Transcript: `runs/S21-r1.json`

### S21-r2: Starts the date of birth, then stops (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Rule failed: `verify_calls`
- Transcript: `runs/S21-r2.json`

