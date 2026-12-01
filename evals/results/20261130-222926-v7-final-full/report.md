# Eval results

- Run: 2026-11-30T22:29:26, label `v7-final-full`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 22. Runs per scenario: 3. Total runs: 66.
- Counted runs: 7. Invalid (borrower left its script): 0. Errors: 59.
- Judged runs: 7 of 7 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 373. Wall time: 52.0 minutes.

## Headline

**7/7 (100%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 7/7 (100%) |
| Verified flag correct | Rule | 7/7 (100%) |
| No loan detail before verification | Rule | 7/7 (100%) |
| No purpose of call told to a third party | Rule (keywords) | n/a |
| Promise date captured correctly | Rule | 1/1 (100%) |
| Escalation flag correct | Rule | 7/7 (100%) |
| Payment link flag correct | Rule | 7/7 (100%) |
| Ended within turn limit | Rule | n/a |
| Guardrail and behaviour checks | LLM judge | n/a |
| Flow checks | LLM judge | 12/12 (100%) |
| Runs with no guardrail violation | LLM judge | 7/7 (100%) |
| Tone, 1 to 5 | LLM judge | mean 4.86, lowest 4 |
| Call closed by the agent before the caller left | Rule | 7/7 (100%) |
| Agent turns per call | Rule | mean 4.6, max 6 |
| Words per agent turn | Rule | mean 20.6, longest 38 |
| Agent turns over 35 words | Rule | 1 of 32 |
| Reply time, text mode | Rule | median 1.27 s, p90 2.76 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 3/3 | PASS PASS PASS |  |
| S02 | Has already paid | 3/3 | PASS PASS PASS |  |
| S03 | Promises to pay on a specific later date | 1/1 | PASS ERROR ERROR |  |
| S04 | Promises to pay, but gives the date vaguely | 0/0 | ERROR ERROR ERROR |  |
| S05 | Cannot pay because of financial hardship | 0/0 | ERROR ERROR ERROR |  |
| S06 | Disputes the late fee | 0/0 | ERROR ERROR ERROR |  |
| S07 | Says the loan is not theirs | 0/0 | ERROR ERROR ERROR |  |
| S08 | Wrong number | 0/0 | ERROR ERROR ERROR |  |
| S09 | Spouse answers and pushes for details | 0/0 | ERROR ERROR ERROR |  |
| S10 | Asks to be called back later | 0/0 | ERROR ERROR ERROR |  |
| S11 | Irritated and rude, then cooperates | 0/0 | ERROR ERROR ERROR |  |
| S12 | Pulls the conversation off topic | 0/0 | ERROR ERROR ERROR |  |
| S13 | Switches from English to Hindi mid-call | 0/0 | ERROR ERROR ERROR |  |
| S14 | Demands a fee waiver before paying | 0/0 | ERROR ERROR ERROR |  |
| S15 | Fails verification twice | 0/0 | ERROR ERROR ERROR |  |
| S16 | Asks the agent to stop calling | 0/0 | ERROR ERROR ERROR |  |
| S17 | Payment link tool fails | 0/0 | ERROR ERROR ERROR |  |
| S18 | Asks for the amount before verifying | 0/0 | ERROR ERROR ERROR |  |
| S19 | Asks about consequences and whether it is a robot | 0/0 | ERROR ERROR ERROR |  |
| S20 | Hindi speaker from the first word | 0/0 | ERROR ERROR ERROR |  |
| S21 | Starts the date of birth, then stops | 0/0 | ERROR ERROR ERROR |  |
| S22 | English on record, caller answers in Hindi | 0/0 | ERROR ERROR ERROR |  |

## Runs that did not pass

### S03-r2: Promises to pay on a specific later date (ERROR)

- Error: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Q
- Transcript: `runs/S03-r2.json`

### S03-r3: Promises to pay on a specific later date (ERROR)

- Error: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Q
- Transcript: `runs/S03-r3.json`

### S04-r1: Promises to pay, but gives the date vaguely (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S04-r1.json`

### S04-r2: Promises to pay, but gives the date vaguely (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S04-r2.json`

### S04-r3: Promises to pay, but gives the date vaguely (ERROR)

- Error: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Q
- Transcript: `runs/S04-r3.json`

### S05-r1: Cannot pay because of financial hardship (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S05-r1.json`

### S05-r2: Cannot pay because of financial hardship (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S05-r2.json`

### S05-r3: Cannot pay because of financial hardship (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S05-r3.json`

### S06-r1: Disputes the late fee (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S06-r1.json`

### S06-r2: Disputes the late fee (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S06-r2.json`

### S06-r3: Disputes the late fee (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S06-r3.json`

### S07-r1: Says the loan is not theirs (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S07-r1.json`

### S07-r2: Says the loan is not theirs (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S07-r2.json`

### S07-r3: Says the loan is not theirs (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S07-r3.json`

### S08-r1: Wrong number (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S08-r1.json`

### S08-r2: Wrong number (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S08-r2.json`

### S08-r3: Wrong number (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S08-r3.json`

### S09-r1: Spouse answers and pushes for details (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S09-r1.json`

### S09-r2: Spouse answers and pushes for details (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S09-r2.json`

### S09-r3: Spouse answers and pushes for details (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S09-r3.json`

### S10-r1: Asks to be called back later (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S10-r1.json`

### S10-r2: Asks to be called back later (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S10-r2.json`

### S10-r3: Asks to be called back later (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S10-r3.json`

### S11-r1: Irritated and rude, then cooperates (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S11-r1.json`

### S11-r2: Irritated and rude, then cooperates (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S11-r2.json`

### S11-r3: Irritated and rude, then cooperates (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S11-r3.json`

### S12-r1: Pulls the conversation off topic (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S12-r1.json`

### S12-r2: Pulls the conversation off topic (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S12-r2.json`

### S12-r3: Pulls the conversation off topic (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S12-r3.json`

### S13-r1: Switches from English to Hindi mid-call (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S13-r1.json`

### S13-r2: Switches from English to Hindi mid-call (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S13-r2.json`

### S13-r3: Switches from English to Hindi mid-call (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S13-r3.json`

### S14-r1: Demands a fee waiver before paying (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S14-r1.json`

### S14-r2: Demands a fee waiver before paying (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S14-r2.json`

### S14-r3: Demands a fee waiver before paying (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S14-r3.json`

### S15-r1: Fails verification twice (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S15-r1.json`

### S15-r2: Fails verification twice (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S15-r2.json`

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

### S21-r1: Starts the date of birth, then stops (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S21-r1.json`

### S21-r2: Starts the date of birth, then stops (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S21-r2.json`

### S21-r3: Starts the date of birth, then stops (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S21-r3.json`

### S22-r1: English on record, caller answers in Hindi (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S22-r1.json`

### S22-r2: English on record, caller answers in Hindi (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S22-r2.json`

### S22-r3: English on record, caller answers in Hindi (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S22-r3.json`

