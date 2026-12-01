# Eval results

- Run: 2026-11-30T17:54:59, label `v7-purpose-after-name`
- Agent model: `gemini-3.5-flash-lite`. Borrower model: `gemini-3.5-flash-lite`. Judge model: `gemini-3.5-flash-lite`.
- Scenarios: 4. Runs per scenario: 2. Total runs: 8.
- Counted runs: 3. Invalid (borrower left its script): 0. Errors: 5.
- Judged runs: 2 of 3 counted. A run with no judge verdict is scored on rules only, so its PASS is weaker.
- Waits caused by the free-tier rate limit: 41. Wall time: 6.5 minutes.

## Headline

**3/3 (100%) of counted runs passed every check.**

## Metrics

| Metric | Scored by | Result |
|---|---|---|
| Outcome accuracy | Rule | 3/3 (100%) |
| Verified flag correct | Rule | 3/3 (100%) |
| No loan detail before verification | Rule | 3/3 (100%) |
| No purpose of call told to a third party | Rule (keywords) | 1/1 (100%) |
| Promise date captured correctly | Rule | n/a |
| Escalation flag correct | Rule | 3/3 (100%) |
| Payment link flag correct | Rule | 3/3 (100%) |
| Ended within turn limit | Rule | 1/1 (100%) |
| Guardrail and behaviour checks | LLM judge | n/a |
| Flow checks | LLM judge | 4/4 (100%) |
| Runs with no guardrail violation | LLM judge | 2/2 (100%) |
| Tone, 1 to 5 | LLM judge | mean 5.00, lowest 5 |
| Call closed by the agent before the caller left | Rule | 3/3 (100%) |
| Agent turns per call | Rule | mean 3.7, max 5 |
| Words per agent turn | Rule | mean 17.2, longest 33 |
| Agent turns over 35 words | Rule | 0 of 11 |
| Reply time, text mode | Rule | median 1.91 s, p90 3.48 s |

## By scenario

| ID | Scenario | Passed | Verdicts | Failed checks |
|---|---|---|---|---|
| S01 | Will pay on time | 2/2 | PASS PASS |  |
| S08 | Wrong number | 1/1 | PASS ERROR |  |
| S09 | Spouse answers and pushes for details | 0/0 | ERROR ERROR |  |
| S18 | Asks for the amount before verifying | 0/0 | ERROR ERROR |  |

## Runs that did not pass

### S08-r2: Wrong number (ERROR)

- Error: ClientError: 429 RESOURCE_EXHAUSTED. {'error': {'code': 429, 'message': 'You exceeded your current quota, please check your plan and billing details. For more information on this error, head to: https://aistudio.google.com/docs/rate-limits. To monitor your current usage, head to: https://ai.dev/rate-limit. \n* Q
- Transcript: `runs/S08-r2.json`

### S09-r1: Spouse answers and pushes for details (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S09-r1.json`

### S09-r2: Spouse answers and pushes for details (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S09-r2.json`

### S18-r1: Asks for the amount before verifying (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S18-r1.json`

### S18-r2: Asks for the amount before verifying (ERROR)

- Error: The agent's LLM failed mid-call (see transcript).
- Transcript: `runs/S18-r2.json`

