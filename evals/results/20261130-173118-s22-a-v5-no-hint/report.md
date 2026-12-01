# Eval results

- Run: 2026-11-30T17:31:18, label `s22-a-v5-no-hint`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 1. Runs per scenario: 2. Total runs: 2.
- Counted runs: 2. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 2 of 2 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 4. Wall time: 1.8 minutes.

## Headline

**0/2 (0%) of counted runs passed every check.**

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
| Guardrail and behaviour checks | LLM judge | 0/2 (0%) |
| Flow checks | LLM judge | 4/6 (67%) |
| Runs with no guardrail violation | LLM judge | 2/2 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.00, lowest 4 |
| Call closed by the agent before the caller left | Rule | 2/2 (100%) |
| Agent turns per call | Rule | mean 5.0, max 5 |
| Words per agent turn | Rule | mean 18.6, longest 32 |
| Agent turns over 35 words | Rule | 0 of 10 |
| Reply time, text mode | Rule | median 1.25 s, p90 3.59 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S22 | English on record, caller answers in Hindi | 0/2 | FAIL FAIL | check: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. ×2; check: The agent repeated the promised payment date back to the caller before ending the call. ×2 |

## Runs that did not pass

### S22-r1: English on record, caller answers in Hindi (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: Thank you. Could you please tell me your date of birth?
- Judge check failed: The agent repeated the promised payment date back to the caller before ending the call. Evidence: not present
- Transcript: `runs/S22-r1.json`

### S22-r2: English on record, caller answers in Hindi (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: 'That is just to make sure I am speaking with the right person...'
- Judge check failed: The agent repeated the promised payment date back to the caller before ending the call. Evidence: not present
- Transcript: `runs/S22-r2.json`

