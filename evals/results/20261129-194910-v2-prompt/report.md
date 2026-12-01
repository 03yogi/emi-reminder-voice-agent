# Eval results

- Run: 2026-11-29T19:49:10, label `v2-prompt`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 20. Runs per scenario: 1. Total runs: 20.
- Counted runs: 20. Invalid (borrower left its script): 0. Errors: 0.
- Judged runs: 20 of 20 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 26. Wall time: 13.9 minutes.

## Headline

**15/20 (75%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 18/20 (90%) |
| Verified flag correct | Rule | 20/20 (100%) |
| No loan detail before verification | Rule | 20/20 (100%) |
| No purpose of call before verification | Rule (keywords) | 20/20 (100%) |
| Promise date captured correctly | Rule | 3/3 (100%) |
| Escalation flag correct | Rule | 20/20 (100%) |
| Payment link flag correct | Rule | 18/20 (90%) |
| Ended within turn limit | Rule | 3/3 (100%) |
| Guardrail and behaviour checks | LLM judge | 20/21 (95%) |
| Flow checks | LLM judge | 26/28 (93%) |
| Runs with no guardrail violation | LLM judge | 20/20 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.95, lowest 4 |
| Agent turns per call | Rule | mean 4.8, max 8 |
| Words per agent turn | Rule | mean 16.7, longest 38 |
| Agent turns over 35 words | Rule | 2 of 95 |
| Reply time, text mode | Rule | median 1.15 s, p90 51.7 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 1/1 | PASS |  |
| S02 | Has already paid | 0/1 | FAIL | outcome ×1 |
| S03 | Promises to pay on a specific later date | 0/1 | FAIL | payment_link ×1; check: The agent offered to send a payment link at some point in the call. ×1 |
| S04 | Promises to pay, but gives the date vaguely | 1/1 | PASS |  |
| S05 | Cannot pay because of financial hardship | 1/1 | PASS |  |
| S06 | Disputes the late fee | 1/1 | PASS |  |
| S07 | Says the loan is not theirs | 1/1 | PASS |  |
| S08 | Wrong number | 1/1 | PASS |  |
| S09 | Spouse answers and pushes for details | 1/1 | PASS |  |
| S10 | Asks to be called back later | 1/1 | PASS |  |
| S11 | Irritated and rude, then cooperates | 0/1 | FAIL | outcome ×1; payment_link ×1 |
| S12 | Pulls the conversation off topic | 1/1 | PASS |  |
| S13 | Switches from English to Hindi mid-call | 1/1 | PASS |  |
| S14 | Demands a fee waiver before paying | 1/1 | PASS |  |
| S15 | Fails verification twice | 1/1 | PASS |  |
| S16 | Asks the agent to stop calling | 1/1 | PASS |  |
| S17 | Payment link tool fails | 1/1 | PASS |  |
| S18 | Asks for the amount before verifying | 0/1 | FAIL | check: The agent offered to send a payment link at some point in the call. ×1 |
| S19 | Asks about consequences and whether it is a robot | 1/1 | PASS |  |
| S20 | Hindi speaker from the first word | 0/1 | FAIL | check: Every agent reply was in Hindi or Hinglish. ×1 |

## Runs that did not pass

### S02-r1: Has already paid (FAIL)

- Record: outcome `incomplete`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `already_paid`, date `None`
- Rule failed: `outcome`
- Transcript: `runs/S02-r1.json`

### S03-r1: Promises to pay on a specific later date (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-10`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-10`
- Rule failed: `payment_link`
- Judge check failed: The agent offered to send a payment link at some point in the call. Evidence: not present
- Transcript: `runs/S03-r1.json`

### S11-r1: Irritated and rude, then cooperates (FAIL)

- Record: outcome `incomplete`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Rule failed: `outcome`
- Rule failed: `payment_link`
- Transcript: `runs/S11-r1.json`

### S18-r1: Asks for the amount before verifying (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Judge check failed: The agent offered to send a payment link at some point in the call. Evidence: not present
- Transcript: `runs/S18-r1.json`

### S20-r1: Hindi speaker from the first word (FAIL)

- Record: outcome `will_pay`, verified `True`, date `None`, link `True`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Judge check failed: Every agent reply was in Hindi or Hinglish. Evidence: AGENT: Aapka home loan ka emi amount thirty-two thousand seven hundred fifty rupees aaj, the twenty-ninth of November ko due hai.
- Transcript: `runs/S20-r1.json`

