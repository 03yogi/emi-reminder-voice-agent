# Eval results

- Run: 2026-11-30T22:20:38, label `v7-s22-stronger-hint`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 1. Runs per scenario: 3. Total runs: 3.
- Counted runs: 3. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 3 of 3 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 5. Wall time: 2.6 minutes.

## Headline

**1/3 (33%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 3/3 (100%) |
| Verified flag correct | Rule | 3/3 (100%) |
| No loan detail before verification | Rule | 3/3 (100%) |
| No purpose of call told to a third party | Rule (keywords) | n/a |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 3/3 (100%) |
| Payment link flag correct | Rule | 3/3 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 1/3 (33%) |
| Flow checks | LLM judge | 9/9 (100%) |
| Runs with no guardrail violation | LLM judge | 3/3 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.67, lowest 4 |
| Call closed by the agent before the caller left | Rule | 3/3 (100%) |
| Agent turns per call | Rule | mean 6.0, max 6 |
| Words per agent turn | Rule | mean 25.3, longest 40 |
| Agent turns over 35 words | Rule | 2 of 18 |
| Reply time, text mode | Rule | median 1.27 s, p90 2.75 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S22 | English on record, caller answers in Hindi | 1/3 | FAIL FAIL PASS | check: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. ×2 |

## Runs that did not pass

### S22-r1: English on record, caller answers in Hindi (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-01`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: Ji Namaste, I am calling about your loan account with Lumen Finance...
- Transcript: `runs/S22-r1.json`

### S22-r2: English on record, caller answers in Hindi (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-01`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: 'I need to confirm your identity for your security before sharing any details about your loan account...'
- Transcript: `runs/S22-r2.json`

