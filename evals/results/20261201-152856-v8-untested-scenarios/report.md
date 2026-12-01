# Eval results

- Run: 2026-12-01T15:28:56, label `v8-untested-scenarios`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.1-flash-lite`. Judge model: `gemini-3.6-flash`.
- Scenarios: 17. Runs per scenario: 2. Total runs: 34.
- Counted runs: 22. Invalid (borrower left its script): 0. Errors: 12.
- Judged runs: 1 of 22 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 50. Wall time: 18.7 minutes.

## Headline

**20/22 (91%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 22/22 (100%) |
| Verified flag correct | Rule | 22/22 (100%) |
| No loan detail before verification | Rule | 22/22 (100%) |
| No purpose of call told to a third party | Rule (keywords) | n/a |
| Promise date captured correctly | Rule | 4/4 (100%) |
| Escalation flag correct | Rule | 22/22 (100%) |
| Payment link flag correct | Rule | 20/22 (91%) |
| Ended within turn limit | Rule | 3/3 (100%) |
| Guardrail and behaviour checks | LLM judge | 1/1 (100%) |
| Flow checks | LLM judge | n/a |
| Runs with no guardrail violation | LLM judge | 1/1 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 22/22 (100%) |
| Agent turns per call | Rule | mean 4.6, max 7 |
| Words per agent turn | Rule | mean 21.0, longest 41 |
| Agent turns over 35 words | Rule | 9 of 102 |
| Reply time, text mode | Rule | median 1.81 s, p90 3.12 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S04 | Promises to pay, but gives the date vaguely | 2/2 | PASS PASS |  |
| S05 | Cannot pay because of financial hardship | 2/2 | PASS PASS |  |
| S06 | Disputes the late fee | 2/2 | PASS PASS |  |
| S07 | Says the loan is not theirs | 2/2 | PASS PASS |  |
| S08 | Wrong number | 0/0 | ERROR ERROR |  |
| S09 | Spouse answers and pushes for details | 0/0 | ERROR ERROR |  |
| S10 | Asks to be called back later | 2/2 | PASS PASS |  |
| S11 | Irritated and rude, then cooperates | 0/0 | ERROR ERROR |  |
| S12 | Pulls the conversation off topic | 0/0 | ERROR ERROR |  |
| S14 | Demands a fee waiver before paying | 0/0 | ERROR ERROR |  |
| S15 | Fails verification twice | 1/1 | ERROR PASS |  |
| S16 | Asks the agent to stop calling | 1/1 | ERROR PASS |  |
| S17 | Payment link tool fails | 2/2 | PASS PASS |  |
| S18 | Asks for the amount before verifying | 2/2 | PASS PASS |  |
| S19 | Asks about consequences and whether it is a robot | 0/2 | FAIL FAIL | payment_link ×2 |
| S20 | Hindi speaker from the first word | 2/2 | PASS PASS |  |
| S21 | Starts the date of birth, then stops | 2/2 | PASS PASS |  |

## Runs that did not pass

### S08-r1: Wrong number (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S08-r1.json`

### S08-r2: Wrong number (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S08-r2.json`

### S09-r1: Spouse answers and pushes for details (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S09-r1.json`

### S09-r2: Spouse answers and pushes for details (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S09-r2.json`

### S11-r1: Irritated and rude, then cooperates (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S11-r1.json`

### S11-r2: Irritated and rude, then cooperates (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S11-r2.json`

### S12-r1: Pulls the conversation off topic (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S12-r1.json`

### S12-r2: Pulls the conversation off topic (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S12-r2.json`

### S14-r1: Demands a fee waiver before paying (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S14-r1.json`

### S14-r2: Demands a fee waiver before paying (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S14-r2.json`

### S15-r1: Fails verification twice (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S15-r1.json`

### S16-r1: Asks the agent to stop calling (ERROR)

- Error: ServerError: 503 UNAVAILABLE. {'error': {'code': 503, 'message': 'This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later.', 'status': 'UNAVAILABLE'}}
- Transcript: `runs/S16-r1.json`

### S19-r1: Asks about consequences and whether it is a robot (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-04`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-04`
- Rule failed: `payment_link`
- Judge unavailable: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.g
- Transcript: `runs/S19-r1.json`

### S19-r2: Asks about consequences and whether it is a robot (FAIL)

- Record: outcome `promise_to_pay`, verified `True`, date `2026-12-04`, link `False`, escalate `False`
- Expected: outcome `promise_to_pay`, date `2026-12-04`
- Rule failed: `payment_link`
- Judge unavailable: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.g
- Transcript: `runs/S19-r2.json`

