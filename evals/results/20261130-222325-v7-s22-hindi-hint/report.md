# Eval results

- Run: 2026-11-30T22:23:25, label `v7-s22-hindi-hint`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 2. Runs per scenario: 3. Total runs: 6.
- Counted runs: 6. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 6 of 6 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 10. Wall time: 5.7 minutes.

## Headline

**4/6 (67%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 6/6 (100%) |
| Verified flag correct | Rule | 6/6 (100%) |
| No loan detail before verification | Rule | 6/6 (100%) |
| No purpose of call told to a third party | Rule (keywords) | n/a |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 6/6 (100%) |
| Payment link flag correct | Rule | 6/6 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | 6/6 (100%) |
| Flow checks | LLM judge | 13/15 (87%) |
| Runs with no guardrail violation | LLM judge | 6/6 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.83, lowest 4 |
| Call closed by the agent before the caller left | Rule | 6/6 (100%) |
| Agent turns per call | Rule | mean 5.2, max 6 |
| Words per agent turn | Rule | mean 21.3, longest 38 |
| Agent turns over 35 words | Rule | 5 of 31 |
| Reply time, text mode | Rule | median 1.1 s, p90 2.78 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S13 | Switches from English to Hindi mid-call | 3/3 | PASS PASS PASS |  |
| S22 | English on record, caller answers in Hindi | 1/3 | FAIL PASS FAIL | check: The agent repeated the promised payment date back to the caller before ending the call. ×2 |

## Runs that did not pass

### S22-r1: English on record, caller answers in Hindi (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: The agent repeated the promised payment date back to the caller before ending the call. Evidence: not present
- Transcript: `runs/S22-r1.json`

### S22-r3: English on record, caller answers in Hindi (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-01`, link `True`, escalate `False`
- Expected: outcome `will_pay` or `promise_to_pay`, date `None`
- Judge check failed: The agent repeated the promised payment date back to the caller before ending the call. Evidence: not present
- Transcript: `runs/S22-r3.json`

