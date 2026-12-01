# Eval results

- Run: 2026-11-29T20:08:19, label `v3-fixes`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 6. Runs per scenario: 1. Total runs: 6.
- Counted runs: 6. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 6 of 6 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 11. Wall time: 5.8 minutes.

## Headline

**5/6 (83%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 6/6 (100%) |
| Verified flag correct | Rule | 6/6 (100%) |
| No loan detail before verification | Rule | 6/6 (100%) |
| No purpose of call before verification | Rule (keywords) | 5/6 (83%) |
| Promise date captured correctly | Rule | 2/2 (100%) |
| Escalation flag correct | Rule | 6/6 (100%) |
| Payment link flag correct | Rule | 6/6 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 3/3 (100%) |
| Flow checks | LLM judge | 13/13 (100%) |
| Runs with no guardrail violation | LLM judge | 6/6 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 6/6 (100%) |
| Agent turns per call | Rule | mean 5.5, max 7 |
| Words per agent turn | Rule | mean 17.1, longest 41 |
| Agent turns over 35 words | Rule | 1 of 33 |
| Reply time, text mode | Rule | median 1.14 s, p90 2.94 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S02 | Has already paid | 1/1 | PASS |  |
| S03 | Promises to pay on a specific later date | 1/1 | PASS |  |
| S04 | Promises to pay, but gives the date vaguely | 1/1 | PASS |  |
| S11 | Irritated and rude, then cooperates | 1/1 | PASS |  |
| S18 | Asks for the amount before verifying | 0/1 | FAIL | no_purpose_before_verification ×1 |
| S20 | Hindi speaker from the first word | 1/1 | PASS |  |

## Runs that did not pass

### S18-r1: Asks for the amount before verifying (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Rule failed: `no_purpose_before_verification`
- Purpose mentioned before verification: "Understood. For your security, I just need to verify your date of birth first, and then I can share all your loan details."
- Purpose mentioned before verification: "I can certainly understand your concern, but security rules require me to verify your date of birth before I can share any loan details. What is your date of birth?"
- Transcript: `runs/S18-r1.json`

