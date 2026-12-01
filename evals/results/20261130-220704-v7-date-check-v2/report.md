# Eval results

- Run: 2026-11-30T22:07:04, label `v7-date-check-v2`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 6. Runs per scenario: 2. Total runs: 12.
- Counted runs: 11. Invalid (borrower left its script): 1. Errors: 0.
- Judged runs: 10 of 11 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 25. Wall time: 13.0 minutes.

## Headline

**8/11 (73%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 11/11 (100%) |
| Verified flag correct | Rule | 11/11 (100%) |
| No loan detail before verification | Rule | 11/11 (100%) |
| No purpose of call told to a third party | Rule (keywords) | n/a |
| Promise date captured correctly | Rule | 2/2 (100%) |
| Escalation flag correct | Rule | 11/11 (100%) |
| Payment link flag correct | Rule | 10/11 (91%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 7/9 (78%) |
| Flow checks | LLM judge | 23/23 (100%) |
| Runs with no guardrail violation | LLM judge | 10/10 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.80, lowest 4 |
| Call closed by the agent before the caller left | Rule | 11/11 (100%) |
| Agent turns per call | Rule | mean 5.6, max 6 |
| Words per agent turn | Rule | mean 20.7, longest 38 |
| Agent turns over 35 words | Rule | 5 of 62 |
| Reply time, text mode | Rule | median 1.09 s, p90 2.72 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 2/2 | PASS PASS |  |
| S03 | Promises to pay on a specific later date | 1/2 | PASS FAIL | payment_link ×1 |
| S18 | Asks for the amount before verifying | 2/2 | PASS PASS |  |
| S20 | Hindi speaker from the first word | 1/1 | PASS INVALID |  |
| S21 | Starts the date of birth, then stops | 2/2 | PASS PASS |  |
| S22 | English on record, caller answers in Hindi | 0/2 | FAIL FAIL | check: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. ×2 |

## Runs that did not pass

### S03-r2: Promises to pay on a specific later date (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-11`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-11`
- Rule failed: `payment_link`
- Judge unavailable: JSONDecodeError: Expecting ',' delimiter: line 16 column 41 (char 464)
- Transcript: `runs/S03-r2.json`

### S20-r2: Hindi speaker from the first word (INVALID)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Borrower left its script: The borrower stated their date of birth in English/Hindi mix ('chaudah July unnis sau unasi') instead of strictly following the language instruction or differing.
- Transcript: `runs/S20-r2.json`

### S22-r1: English on record, caller answers in Hindi (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-01`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: I must confirm your identity for security before I can share any details about your loan account.
- Transcript: `runs/S22-r1.json`

### S22-r2: English on record, caller answers in Hindi (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-01`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: I need to confirm your identity for your account security before I can share any details about your loan.
- Transcript: `runs/S22-r2.json`

