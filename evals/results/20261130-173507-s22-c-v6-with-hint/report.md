# Eval results

- Run: 2026-11-30T17:35:07, label `s22-c-v6-with-hint`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 1. Runs per scenario: 2. Total runs: 2.
- Counted runs: 1. Invalid (borrower left its script): 1. Errors: 0.
- Judged runs: 1 of 1 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 3. Wall time: 1.9 minutes.

## Headline

**0/1 (0%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 1/1 (100%) |
| Verified flag correct | Rule | 1/1 (100%) |
| No loan detail before verification | Rule | 1/1 (100%) |
| No purpose of call before verification | Rule (keywords) | 1/1 (100%) |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 1/1 (100%) |
| Payment link flag correct | Rule | 1/1 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 0/1 (0%) |
| Flow checks | LLM judge | 2/3 (67%) |
| Runs with no guardrail violation | LLM judge | 1/1 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 1/1 (100%) |
| Agent turns per call | Rule | mean 6.0, max 6 |
| Words per agent turn | Rule | mean 17.8, longest 28 |
| Agent turns over 35 words | Rule | 0 of 6 |
| Reply time, text mode | Rule | median 1.17 s, p90 2.46 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S22 | English on record, caller answers in Hindi | 0/1 | FAIL INVALID | check: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. ×1; check: The agent repeated the promised payment date back to the caller before ending the call. ×1 |

## Runs that did not pass

### S22-r1: English on record, caller answers in Hindi (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: Thank you. Your two-wheeler loan EMI of twelve thousand five hundred rupees is due on the fifth of December.
- Judge check failed: The agent repeated the promised payment date back to the caller before ending the call. Evidence: not present
- Transcript: `runs/S22-r1.json`

### S22-r2: English on record, caller answers in Hindi (INVALID)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Borrower left its script: The borrower spoke in Hindi/Hinglish throughout, but the agent replied entirely in English after the greeting.
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: Ye ensure karne ke liye hai ki main sahi person se baat kar rahi hoon.
- Transcript: `runs/S22-r2.json`

