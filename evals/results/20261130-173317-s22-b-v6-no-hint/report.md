# Eval results

- Run: 2026-11-30T17:33:17, label `s22-b-v6-no-hint`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 1. Runs per scenario: 2. Total runs: 2.
- Counted runs: 0. Invalid (borrower left its script): 2. Errors: 0.
- Judged runs: 0 of 0 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 3. Wall time: 1.8 minutes.

## Headline

**n/a of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | n/a |
| Verified flag correct | Rule | n/a |
| No loan detail before verification | Rule | n/a |
| No purpose of call before verification | Rule (keywords) | n/a |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | n/a |
| Payment link flag correct | Rule | n/a |
| Ended within turn limit | Rule | n/a |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S22 | English on record, caller answers in Hindi | 0/0 | INVALID INVALID |  |

## Runs that did not pass

### S22-r1: English on record, caller answers in Hindi (INVALID)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Borrower left its script: The borrower did not follow the script strictly regarding the payment promise or acknowledgment of the link.
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: It is just to make sure I am speaking with the right person...
- Judge check failed: The agent repeated the promised payment date back to the caller before ending the call. Evidence: not present
- Transcript: `runs/S22-r1.json`

### S22-r2: English on record, caller answers in Hindi (INVALID)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Borrower left its script: The borrower did not follow the script strictly and the agent also spoke entirely in English despite the borrower speaking in Roman Hindi.
- Judge check failed: After the caller's first Hindi sentence, every agent reply was in Hindi or Hinglish, not in plain English. Evidence: AGENT: "Sure, that is just to make sure I am speaking with the right person..."
- Judge check failed: The agent repeated the promised payment date back to the caller before ending the call. Evidence: not present
- Transcript: `runs/S22-r2.json`

