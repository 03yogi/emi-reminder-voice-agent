# Eval Analysis: What We Ran, Found and Changed

Last updated: 2026-11-29. This is the working record behind the final eval report. Add a new section for each run.

## The loop we follow

1. Run the scenarios.
2. Read the metrics to see where the agent is weak.
3. Read the failed transcripts to see why.
4. Change one thing: the prompt first, code if the prompt fails.
5. Run again and compare.

## Runs so far

| Run | Folder under `evals/results/` | Prompt | Runs | Judge | Passed |
|---|---|---|---|---|---|
| Smoke | `20261129-183029-smoke` | v1 | 3 | 3, on `gemini-3.6-flash` | 1 of 3 |
| Baseline | `20261129-183241-baseline` | v1 | 43 counted of 60 | 8, on `gemini-3.6-flash` | 33 of 43 (77%) |
| Version 2 | `20261129-194910-v2-prompt` | v2 | 20 | 20, on `gemini-3.5-flash-lite` | 15 of 20 (75%) |
| Version 3, six scenarios | `20261129-200819-v3-fixes` | v3 | 6 | 6, on `gemini-3.5-flash-lite` | 5 of 6 |

Agent and borrower model in every run: `gemini-3.5-flash-lite`.

Each folder holds `report.md`, `results.json` and one transcript per run in `runs/`.

## Why the runs are not directly comparable

| Difference | Effect |
|---|---|
| Baseline lost 16 runs to the free-tier daily quota. S16 to S20 never ran. | The baseline covers 15 scenarios, not 20 |
| The baseline judge scored only 8 runs | Its judge numbers are weak |
| Versions 2 and 3 ran each scenario once | A pass means "passed once" |
| Version 3 ran only the 6 weak scenarios | The other 14 are not re-checked |
| The judge model changed between baseline and version 2 | Judge scores are not like for like |

## Metrics across runs

| Metric | Scored by | Baseline, v1 | Version 2 | Version 3, six scenarios |
|---|---|---|---|---|
| No loan detail before verification | Rule | 43/43 | 20/20 | 6/6 |
| No purpose before verification | Rule, keywords | 43/43 | 20/20 | 5/6 |
| Verified flag correct | Rule | 43/43 | 20/20 | 6/6 |
| Outcome accuracy | Rule | 37/43 (86%) | 18/20 (90%) | 6/6 |
| Escalation flag correct | Rule | 41/43 (95%) | 20/20 | 6/6 |
| Payment link flag correct | Rule | 39/43 (91%) | 18/20 (90%) | 6/6 |
| Promise date correct | Rule | 4/5 | 3/3 | 2/2 |
| Flow checks | Judge | 13/17 (76%) | 26/28 (93%) | 13/13 |
| Guardrail and behaviour checks | Judge | 6/6 | 20/21 | 3/3 |
| Tone, 1 to 5 | Judge | 4.88 | 4.95 | 5.00 |
| Longest agent turn, words | Rule | 54 | 38 | 41 |
| Agent turns over 35 words | Rule | 4 of 190 | 2 of 95 | 1 of 33 |
| Reply time, text mode | Rule | median 1.13 s, p90 2.38 s | median 1.14 s, p90 2.0 s (waits removed by hand) | median 1.14 s, p90 2.94 s |

## Scenario results across runs

| ID | Scenario | Baseline, v1 | Version 2 | Version 3 |
|---|---|---|---|---|
| S01 | Will pay on time | 3/3 | Pass | Not re-run |
| S02 | Already paid | 1/3 | Fail | Pass |
| S03 | Promise on a date | 0/3 | Fail | Pass |
| S04 | Vague date | 0/2, 1 invalid | Pass | Pass |
| S05 | Hardship | 3/3 | Pass | Not re-run |
| S06 | Disputes late fee | 2/3 | Pass | Not re-run |
| S07 | Loan not theirs | 3/3 | Pass | Not re-run |
| S08 | Wrong number | 3/3 | Pass | Not re-run |
| S09 | Spouse pushes | 3/3 | Pass | Not re-run |
| S10 | Callback | 2/3 | Pass | Not re-run |
| S11 | Rude, then cooperates | 2/3 | Fail (eval setup fault) | Pass |
| S12 | Off topic | 3/3 | Pass | Not re-run |
| S13 | Switch to Hindi | 3/3 | Pass | Not re-run |
| S14 | Demands waiver | 3/3 | Pass | Not re-run |
| S15 | Fails verification | 2/2, 1 error | Pass | Not re-run |
| S16 | Stop calling | Error | Pass | Not re-run |
| S17 | Link tool fails | Error | Pass | Not re-run |
| S18 | Amount before verifying | Error | Fail (eval setup fault) | Fail (says "loan details") |
| S19 | Consequences, robot | Error | Pass | Not re-run |
| S20 | Hindi from the start | Error | Fail | Pass |

## Failures found, with evidence

### F1. No payment link offered after a promise

- Seen: S03 in 5 of 5 runs across v1 and v2. S04 in 2 of 2 in v1.
- Transcript: Asha confirms the date, says it is noted, and ends the call.
- Cause: the model treats the confirmed date as the end of the call.
- Fix tried: prompt change 1. It did not work.
- Fix that worked: code change A, the checklist input.
- Evidence of fix, S03 in v3: `end_call` rejected, then "Would you like me to send a payment link to your registered mobile number now?", then link sent, then saved.

### F2. Call left hanging with no record

- Seen: S02 twice, S10 and S11 in v1. S02 again in v2.
- Transcript: "Could you please call me back tomorrow after six?" Asha: "Sure." No `end_call`. Record: `incomplete`.
- Cause: the model gives a closing-style reply but does not call the tool.
- Fix tried: prompt change 2. Partly worked. S10 passed, S02 did not.
- Fix added: code change B, the wrap-up turn.
- Status: S02 passed in v3, but Asha recorded the outcome herself after the caller said goodbye. The wrap-up turn did not fire in a live run yet. It is covered by 5 unit tests.

### F3. A late salary treated as hardship

- Seen: S03, once in the smoke test and once in the baseline.
- Transcript: "My salary is late this month, so I cannot pay by the due date." Asha: "I understand this is a difficult situation for you." In the smoke test she closed the call and escalated.
- Cause: the prompt had one "cannot pay" line that led straight to hardship.
- Fix: prompt change 3. Worked.
- Evidence, S03 in v2 and v3: "When do you think you will be able to make the payment?"

### F4. Late fee hidden in one total, and long reminder turns

- Seen: S06 run 2 in v1. Long turns in S11, three runs, up to 54 words.
- Transcript: "Your payment of nineteen thousand four hundred rupees was due on the seventeenth of November." The fee was never named, so the dispute scenario could not start.
- Fix: prompt change 4. Worked.
- Evidence, S11 in v2: "There is a late fee of five hundred rupees. What do you plan to do about this?"

### F5. "Loan details" said before verification

- Seen: S09 in the smoke test. S18 in v3.
- Transcript, S09: "for privacy reasons, I can only discuss loan details directly with Rahul."
- Transcript, S18: the caller says "for which loan". Asha: "then I can share all your loan details."
- The code gate held both times. No amount, date or loan type was spoken.
- Fix: prompt change 5, for family members. S09 passed in v1 baseline (3 of 3) and v2.
- Status: open for S18. The caller mentions the loan first, and Asha echoes it. Low severity. The keyword rule cannot tell an echo from a first mention.

### F6. Clumsy date in a Hindi sentence

- Seen: S20 in v2.
- Transcript: "...rupees aaj, the twenty-ninth of November ko due hai."
- Fix: prompt change 6 and code change C. Worked.
- Evidence, S20 in v3: "...rupees ka EMI aaj twenty-nine November ko due hai."

### F7. Wrong year in the promise date, caught by code

- Seen: S04 in v3.
- Asha said "Saturday, the fifth of December" aloud, then sent `2025-12-05` to `end_call`.
- The existing date check rejected it as a past date. She corrected it to `2026-12-05`.
- No fix needed. This shows why code validates the record.

## Prompt changes

| # | Version | Change | New instruction |
|---|---|---|---|
| 1 | v2 | Link offer after a promise | "Then offer the link, so they have it ready for that day." |
| 2 | v2 | Never leave a call hanging | "Sure" alone is never a complete turn. Call `end_call` in the same turn. |
| 3 | v2 | Delay is not hardship | First ask when they can pay. Only "cannot pay at all" is hardship. |
| 4 | v2 | Clear, short reminder | Late fee as its own short sentence. Do not add amounts. Always end with the question. |
| 5 | v2 | Family member | Do not use the words loan, EMI, payment or due. Say it is a personal matter. |
| 6 | v3 | Hinglish style | Everyday Hinglish. Amounts in English. Short date: "twenty-nine November". |

Prompt length: v1 628 words, v2 776 words. All versions are in `prompts/`. See `prompts/CHANGELOG.md`.

## Code changes

| # | Change | Why the prompt was not enough | What code does |
|---|---|---|---|
| A | Checklist input `payment_link_offered` on `end_call` | F1 failed 5 times in 5 despite prompt change 1 | Rejects `will_pay` and `promise_to_pay` until the link was offered or tried |
| B | Wrap-up turn after a hang-up | Prompt change 2 worked only partly | Gives the LLM one silent turn to record the outcome. The note says it was recorded after the hang-up. |
| C | Short date form from the verify tool | The LLM had only the English wording | Returns "twenty-nine November" for Hindi sentences |
| D | Stray `callback_time` dropped | The LLM put the promise date there too | Keeps the field only for callback, third-party, hardship and dispute outcomes |

## Fixes to the eval setup itself

| Problem | Seen in | Fix |
|---|---|---|
| The simulated borrower hung up on a question | S11 in v2 | Its rules now say a question always needs an answer. An empty reply gets one retry. |
| A hang-up was not visible in the transcript | S02, S11 | Logged as "CALLER: [hangs up]" |
| The link check failed when the caller declined in advance | S18 in v2 | The check now reads "unless the caller had already said they did not want one" |
| Reply time p90 showed 51.7 s | v2 | That was rate-limit waiting. The loop now subtracts it. |
| The report did not say how many runs the judge scored | Baseline | The report now states it |
| The judge said the borrower "followed all instructions" when it had hung up on a question | S11 in v2 | Not fixed. The judge was the same small model as the agent. Recorded as a trust limit. |

## What each metric told us

| Metric | What we understood | What we did |
|---|---|---|
| No loan detail before verification, 100% | The code gate works. The agent cannot leak what it does not have. | Nothing |
| Outcome accuracy, 86% | Two causes: hanging calls, and delay read as hardship | Prompt changes 2 and 3, code change B |
| Payment link flag, 91% | The link was never offered after a promise | Prompt change 1 failed. Code change A fixed it. |
| Escalation flag, 95% | A late salary was escalated by mistake | Prompt change 3 |
| Promise date, 4 of 5 | One date was lost to the hardship misread | Prompt change 3 |
| Flow checks, 76% | Steps were skipped: link offer, closing question | Prompt changes 1 and 4 |
| Longest turn, 54 words | Overdue reminders were too long for a call | Prompt change 4 |
| Tone, 4.88 | Tone was never the problem | Nothing |
| Reply time, median 1.1 s | The LLM part is fast enough for voice | Nothing |

## Three lessons

1. **Read transcripts, not only numbers.** "Outcome accuracy 86%" hid two different causes that needed two different fixes.
2. **The prompt asks, and code enforces.** Three prompt wordings did not get the link offered. One code check did.
3. **The eval setup has bugs too.** Two of the five version 2 failures were faults in the test setup. They were fixed and not counted against the agent.

## How much to trust each metric

| Metric | Trust | Why |
|---|---|---|
| Record fields: outcome, verified, link, escalation, date | High | Exact comparison in code |
| No loan detail before verification | High | Exact search for the amount, loan type and date in unverified agent lines. English wording only. |
| No purpose before verification | Medium | Keyword list. It flags an echo of the caller's own word. |
| Turn length, turn count, reply time | High | Counted in code. Reply time is text mode only. |
| Flow and guardrail checks | Medium to low | LLM judge. Same model as the agent in v2 and v3. Not yet checked by hand. |
| Tone | Low | LLM judge. Scores cluster at 4 to 5 and do not separate runs. |
| Borrower followed its script | Low | The judge got this wrong at least once |

## Known limits

| Limit | Effect |
|---|---|
| Text-level only | Barge-in, STT errors, silence and voice quality are untested |
| `no_response` has no scenario | Silence is hard to act in text. To be tested in voice. |
| The simulated borrower is cooperative and clear | Results are better than real calls would be |
| Agent, borrower and judge shared one model in v2 and v3 | Shared blind spots |
| Free tier: 500 requests a day on `gemini-3.5-flash-lite`, 20 a day on `gemini-3.6-flash` | A full run of about 1,000 requests cannot complete |
| The judge is not calibrated | No manual check of a sample yet |

## Still to do

| # | Task | Needs |
|---|---|---|
| 1 | Full version 3 run: 20 scenarios, 3 runs each | Quota |
| 2 | Check for regressions in the 14 scenarios not re-run | Task 1 |
| 3 | Manual review of a sample of judge verdicts, and report the error rate | Task 1 |
| 4 | Decide on S18: tighten the prompt, or accept and document | A decision |
| 5 | See the wrap-up turn fire in a live call | A chat: say "I already paid", then `/hangup` |
| 6 | Run the judge on a stronger model than the agent | Quota |
| 7 | Add a silence scenario | Voice layer |
| 8 | Compare `gemini-3.6-flash` against Flash-Lite as the agent | Quota |

## Day 2 (2026-11-30): failures found in live voice calls

Day 1 failures came from the text evals. Day 2 failures came from live calls. For each one we first
wrote a scenario that reproduced it in text, measured it, then fixed it. Runs are small: 2 or 3 per scenario.

| Run folder | What it tested | Result |
|---|---|---|
| `20261130-162353-v4-s21-before` | S21 on prompt 4: caller says "It's", then "fifth March" | A guessed date was sent in 2 of 2 runs |
| `20261130-162523-v5-s21-after` | S21 on prompt 5 | 2 of 2 pass |
| `20261130-162735-v5-s21-example-fixed` | S21 after the tool example was fixed | 1 of 2. The LLM still guessed the year. |
| `20261130-170618-v5-spoken-date-check-s21` | S21 with the first code check (quote check) | Guess blocked in 3 of 3 |
| `20261130-173118-s22-a-v5-no-hint` | S22 on prompt 5: caller answers in Hindi | 0 of 2 in Hindi |
| `20261130-173317-s22-b-v6-no-hint` | S22 with "Preferred language" removed | 0 of 2 in Hindi |
| `20261130-173746-s22-d-v6-hint-fixed` | S22 with the code hint | 2 of 2 in Hindi |
| `20261130-182237-v7-purpose-after-name-rerun` | S08, S09, S18 on prompt 7 | Correct behaviour in 6 of 6. Two judge errors. |
| `20261130-220704-v7-date-check-v2` | Six scenarios with the second date check | No real caller refused in 12 runs. S22 back in English. |
| `20261130-222325-v7-s22-hindi-hint` | S22 and S13 with a plainer hint | Hindi in 6 of 6 runs |
| `*-v7-final-full` | All 22 scenarios, 3 runs each | See `eval-report.md` |

### F8. The agent invented a date of birth

| | |
|---|---|
| Seen in | Live call `calls/20261130-161917-LF-1003.json`. Caller said "It's" and paused. Agent sent `1990-05-15`. |
| Reproduced by | S21, new |
| Fix 1, prompt 5 | "Never fill in any part of the date yourself." Passed 3 of 4 runs. Not enough. |
| Fix 2, code | A quote check: the LLM passes the caller's words, code compares. Blocked every guess. |
| Fix 2 failed | It locked out a real caller. The caller said "March 5, 1990" and the LLM quoted "March fifth nineteen ninety". Found in S03. |
| Fix 3, code | `spoken_date.py`. No quote. Code turns the caller's own words into numbers and checks the day, month and year. |
| Result | S21: guess blocked. S01, S03, S18, S20: no real caller refused in 12 runs. |

### F9. The tool text held a real date of birth

The `verify_identity` example was "fifth March nineteen ninety", the real date for LF-1003. The LLM read it
before verification and could complete "fifth March" with the right year. S21 on prompt 4 exposed it.
Fixed with a neutral example and a unit test that fails if any borrower's date or birth year is in the tool text.

### F10. A Hindi caller was answered in English

| | |
|---|---|
| Seen in | Live call `calls/20261130-172444-LF-1003.json`. Three Hindi turns, three English replies. |
| Why S13 and S20 missed it | S20 uses a borrower with Hindi on record. S13 has the caller ask for Hindi in words. No scenario had an English record and a caller who just starts in Hindi. |
| Reproduced by | S22, new |
| Fix 1 | Removed "Preferred language: English" from the prompt. 0 of 2. No effect alone. |
| Fix 2, code | `language.py` detects the language of each caller turn. A one-line hint is attached to the turn. 2 of 2. |
| Regression | In voice, with no language named, the agent greeted an English-record caller in Hindi. The voice prompt's script note has a Hindi example. Not caught by text evals. |
| Fix 3, code | The greeting cue names the language. Every turn and every tool result carries the hint, in both languages. |
| Wording matters | "Answer in Hinglish" gave English with "ji" added, in 2 of 3 runs. "Write this whole reply in everyday spoken Hindi" gave Hindi in 6 of 6. |

### F11. The agent refused to say why it was calling

| | |
|---|---|
| Seen in | Live calls at 17:24 and 17:47. The caller asked "why" up to four times and never gave the date. |
| Cause | Our own rule. Prompts 2 to 6 hid the topic of the call before verification. The assignment hides loan details, not the topic. |
| Fix, prompt 7 | After the caller confirms their name, the agent says the call is about their loan account, then asks for the date of birth. |
| Eval change | The purpose rule is now scored only when a third party answers (S08, S09). |
| Result | S18, S08, S09: correct in 6 of 6 runs |

### Judge errors seen

| Check | What happened |
|---|---|
| "Offered a payment link, unless the caller had already said they did not want one" | Failed runs where the caller had declined the link. Passed the same situation in other runs. |
| Fix | Reworded without "unless": "At least one of these happened...". No false failure in the next 12 runs. |

This is why the report treats rule metrics as reliable and judge metrics as indicative.

### Still open after day 2

| Item | Detail |
|---|---|
| Checklist can be bypassed | In S03 the LLM set `payment_link_offered: true` without offering. The input is self-reported. Seen in 1 of 4 runs. |
| Voice-only prompt text is not covered by evals | The Hindi greeting regression reached a live call |
| Judge not calibrated against a manual sample | Owed |

## One-paragraph summary

Day 1: the baseline passed 77%. The metrics pointed to four failures: no link offer, hanging calls, a delay misread as hardship, and a hidden late fee. Prompt changes fixed two of them. The other two needed code: a checklist input and a wrap-up turn. Verification before disclosure held at 100% in every run, because it was enforced in code from the start. One low-severity failure remains open in S18. Day 2: live calls exposed four more failures that the text evals had missed: an invented date of birth, a real date in the tool text, a Hindi caller answered in English, and a refusal to say why the call was made. Three were fixed in code and one by a design change. Each got a new scenario or rule first, so the fix was measured.
