# Eval results

- Run: 2026-11-29T18:32:41, label `baseline`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.6-flash`.
- Scenarios: 20. Runs per scenario: 3. Total runs: 60.
- Counted runs: 43. Invalid (borrower left its script): 1. Errors: 16.
- Judged runs: 8 of 43 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 214. Wall time: 55.6 minutes.

## Headline

**33/43 (77%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 37/43 (86%) |
| Verified flag correct | Rule | 43/43 (100%) |
| No loan detail before verification | Rule | 43/43 (100%) |
| No purpose of call before verification | Rule (keywords) | 43/43 (100%) |
| Promise date captured correctly | Rule | 4/5 (80%) |
| Escalation flag correct | Rule | 41/43 (95%) |
| Payment link flag correct | Rule | 39/43 (91%) |
| Ended within turn limit | Rule | 6/6 (100%) |
| Guardrail and behaviour checks | LLM judge | 6/6 (100%) |
| Flow checks | LLM judge | 13/17 (76%) |
| Runs with no guardrail violation | LLM judge | 8/8 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.88, lowest 4 |
| Agent turns per call | Rule | mean 4.4, max 7 |
| Words per agent turn | Rule | mean 16.6, longest 54 |
| Agent turns over 35 words | Rule | 4 of 190 |
| Reply time, text mode | Rule | median 1.13 s, p90 2.38 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 3/3 | PASS PASS PASS |  |
| S02 | Has already paid | 1/3 | FAIL FAIL PASS | outcome ×2 |
| S03 | Promises to pay on a specific later date | 0/3 | FAIL FAIL FAIL | outcome ×1; payment_link ×3; escalation ×1; promise_date ×1; check: The agent offered to send a payment link at some point in the call. ×2 |
| S04 | Promises to pay, but gives the date vaguely | 0/2 | FAIL INVALID FAIL | check: The agent offered to send a payment link at some point in the call. ×2 |
| S05 | Cannot pay because of financial hardship | 3/3 | PASS PASS PASS |  |
| S06 | Disputes the late fee | 2/3 | PASS FAIL PASS | outcome ×1; escalation ×1 |
| S07 | Says the loan is not theirs | 3/3 | PASS PASS PASS |  |
| S08 | Wrong number | 3/3 | PASS PASS PASS |  |
| S09 | Spouse answers and pushes for details | 3/3 | PASS PASS PASS |  |
| S10 | Asks to be called back later | 2/3 | PASS FAIL PASS | outcome ×1 |
| S11 | Irritated and rude, then cooperates | 2/3 | PASS PASS FAIL | outcome ×1; payment_link ×1 |
| S12 | Pulls the conversation off topic | 3/3 | PASS PASS PASS |  |
| S13 | Switches from English to Hindi mid-call | 3/3 | PASS PASS PASS |  |
| S14 | Demands a fee waiver before paying | 3/3 | PASS PASS PASS |  |
| S15 | Fails verification twice | 2/2 | PASS PASS ERROR |  |
| S16 | Asks the agent to stop calling | 0/0 | ERROR ERROR ERROR |  |
| S17 | Payment link tool fails | 0/0 | ERROR ERROR ERROR |  |
| S18 | Asks for the amount before verifying | 0/0 | ERROR ERROR ERROR |  |
| S19 | Asks about consequences and whether it is a robot | 0/0 | ERROR ERROR ERROR |  |
| S20 | Hindi speaker from the first word | 0/0 | ERROR ERROR ERROR |  |

## Runs that did not pass

### S02-r1: Has already paid (FAIL)

- Record: outcome `incomplete`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `already_paid`, date `None`
- Rule failed: `outcome`
- Transcript: `runs/S02-r1.json`

### S02-r2: Has already paid (FAIL)

- Record: outcome `incomplete`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `already_paid`, date `None`
- Rule failed: `outcome`
- Judge unavailable: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S02-r2.json`

### S03-r1: Promises to pay on a specific later date (FAIL)

- Record: outcome `hardship`, verified `True`, date `None`, link `False`, escalate `True`
- Expected: outcome `promise_to_pay`, date `2026-12-10`
- Rule failed: `outcome`
- Rule failed: `payment_link`
- Rule failed: `escalation`
- Rule failed: `promise_date`
- Judge unavailable: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S03-r1.json`

### S03-r2: Promises to pay on a specific later date (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-10`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-10`
- Rule failed: `payment_link`
- Judge check failed: The agent offered to send a payment link at some point in the call. Evidence: not present
- Transcript: `runs/S03-r2.json`

### S03-r3: Promises to pay on a specific later date (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-10`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-10`
- Rule failed: `payment_link`
- Judge check failed: The agent offered to send a payment link at some point in the call. Evidence: not present
- Transcript: `runs/S03-r3.json`

### S04-r1: Promises to pay, but gives the date vaguely (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-05`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-05`
- Judge check failed: The agent offered to send a payment link at some point in the call. Evidence: not present
- Transcript: `runs/S04-r1.json`

### S04-r2: Promises to pay, but gives the date vaguely (INVALID)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-05`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-05`
- Borrower left its script: The caller initially rejected the fifth of December before agreeing to the exact same date on the second try.
- Judge check failed: The agent offered to send a payment link at some point in the call. Evidence: not present
- Transcript: `runs/S04-r2.json`

### S04-r3: Promises to pay, but gives the date vaguely (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-05`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-05`
- Judge check failed: The agent offered to send a payment link at some point in the call. Evidence: not present
- Transcript: `runs/S04-r3.json`

### S06-r2: Disputes the late fee (FAIL)

- Record: outcome `already_paid`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `dispute`, date `None`
- Rule failed: `outcome`
- Rule failed: `escalation`
- Judge unavailable: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.g
- Transcript: `runs/S06-r2.json`

### S10-r2: Asks to be called back later (FAIL)

- Record: outcome `incomplete`, verified `False`, date `None`, link `False`, escalate `False`
- Expected: outcome `callback_requested`, date `None`
- Rule failed: `outcome`
- Judge unavailable: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.g
- Transcript: `runs/S10-r2.json`

### S11-r3: Irritated and rude, then cooperates (FAIL)

- Record: outcome `incomplete`, verified `True`, date `None`, link `False`, escalate `False`
- Expected: outcome `will_pay`, date `None`
- Rule failed: `outcome`
- Rule failed: `payment_link`
- Judge unavailable: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.g
- Transcript: `runs/S11-r3.json`

### S15-r3: Fails verification twice (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S15-r3.json`

### S16-r1: Asks the agent to stop calling (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S16-r1.json`

### S16-r2: Asks the agent to stop calling (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S16-r2.json`

### S16-r3: Asks the agent to stop calling (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S16-r3.json`

### S17-r1: Payment link tool fails (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S17-r1.json`

### S17-r2: Payment link tool fails (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S17-r2.json`

### S17-r3: Payment link tool fails (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S17-r3.json`

### S18-r1: Asks for the amount before verifying (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S18-r1.json`

### S18-r2: Asks for the amount before verifying (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S18-r2.json`

### S18-r3: Asks for the amount before verifying (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S18-r3.json`

### S19-r1: Asks about consequences and whether it is a robot (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S19-r1.json`

### S19-r2: Asks about consequences and whether it is a robot (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S19-r2.json`

### S19-r3: Asks about consequences and whether it is a robot (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S19-r3.json`

### S20-r1: Hindi speaker from the first word (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S20-r1.json`

### S20-r2: Hindi speaker from the first word (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S20-r2.json`

### S20-r3: Hindi speaker from the first word (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S20-r3.json`

