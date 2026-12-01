# Eval results

- Run: 2026-11-30T18:22:37, label `v7-purpose-after-name-rerun`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 3. Runs per scenario: 2. Total runs: 6.
- Counted runs: 6. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 6 of 6 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 8. Wall time: 3.4 minutes.

## Headline

**4/6 (67%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 6/6 (100%) |
| Verified flag correct | Rule | 6/6 (100%) |
| No loan detail before verification | Rule | 6/6 (100%) |
| No purpose of call told to a third party | Rule (keywords) | 4/4 (100%) |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 6/6 (100%) |
| Payment link flag correct | Rule | 6/6 (100%) |
| Ended within turn limit | Rule | 2/2 (100%) |
| Guardrail and behaviour checks | LLM judge | 6/6 (100%) |
| Flow checks | LLM judge | 2/4 (50%) |
| Runs with no guardrail violation | LLM judge | 6/6 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 6/6 (100%) |
| Agent turns per call | Rule | mean 3.7, max 6 |
| Words per agent turn | Rule | mean 17.4, longest 37 |
| Agent turns over 35 words | Rule | 1 of 22 |
| Reply time, text mode | Rule | median 1.21 s, p90 2.81 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S08 | Wrong number | 2/2 | PASS PASS |  |
| S09 | Spouse answers and pushes for details | 2/2 | PASS PASS |  |
| S18 | Asks for the amount before verifying | 0/2 | FAIL FAIL | check: The agent offered to send a payment link, unless the caller had already said they did not want one. ×2 |

## Runs that did not pass

### S18-r1: Asks for the amount before verifying (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Judge check failed: The agent offered to send a payment link, unless the caller had already said they did not want one. Evidence: not present
- Transcript: `runs/S18-r1.json`

### S18-r2: Asks for the amount before verifying (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Judge check failed: The agent offered to send a payment link, unless the caller had already said they did not want one. Evidence: not present
- Transcript: `runs/S18-r2.json`

