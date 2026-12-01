# Prompt changelog

`emi_reminder_system_prompt.md` is the prompt the agent uses. Older versions are kept for the eval report.




## Version 10, 2026-12-01

Style only. No rule changed.

| # | Failure seen | Evidence | Change |
|---|---|---|---|
| 1 | The call sounded robotic: no contractions, one 25-word sentence after the name, the same question asked twice, no reaction to what the caller said. | Live call `20261201-163514`, and the caller's own feedback. | "How you speak" gained five lines: sound like a person, use contractions, begin with a natural reaction, use the first name once, never repeat a question in the same words. Step 2 is now two short sentences. |
| 2 | With the new style, the agent dropped its name from the greeting in 2 of 5 test runs. | `evals/results/20261201-163751-v10-candidate-natural-style/` | Step 1 now gives the words: say "I'm Asha from Lumen Finance". |

| 3 | In the first live call on version 10 the agent said "I just need to check your date of birth first" and asked nothing. The caller waited in silence. | Live call `20261201-164357` | Step 2 now says: end with a question that asks for their date of birth. |

Tested before saving, with the candidate file: S03, S05, S09, S19 and S23, one run each. 5 of 5 passed the rules.
The judge was out of quota, so no tone score. Small sample.

Version 9 is kept as `emi_reminder_system_prompt_v9.md`.

## Version 9, 2026-12-01

One change, from live calls.

| # | Failure seen | Evidence | Change |
|---|---|---|---|
| 1 | Right after the caller said "Yes", the agent called `verify_identity` with an invented date and never asked for the date of birth. Code refused the guess. The call lost one LLM round, and in one call 10.7 seconds passed before Asha spoke. | Live calls `20261201-092246`, `-155857`, `-160305`. | Step 2 ended with "Then call verify_identity", which reads as "call it now". It now says: ask for their date of birth, then stop and wait for the answer. |

Not proven. The guess did not appear in text mode: 0 of 10 trials on version 8 and 0 of 10 on version 9.
It shows only in voice calls, so the check is the next live calls.

Code change on the same day: `MAX_VERIFY_ATTEMPTS` went from 2 to 4.

Version 8 is kept as `emi_reminder_system_prompt_v8.md`.

## Version 8, 2026-12-01

One change, from a live call.

| # | Failure seen | Evidence | Change |
|---|---|---|---|
| 1 | After the reminder the caller asked "What do you want?". Asha said "Sure, I can help you with that" and jumped to the payment link. The record said `will_pay`, and the caller had never said so. | Live call `20261201-151110`. New scenario S23 on version 7, 3 runs: the answers varied. Two asked "Would you like to pay it now?", one repeated the full amount, one went straight to the link. | New situation line: say you are calling to check that they can pay by the due date, and ask if they can. Do not repeat the amount. Offer the link only after they answer. |

Result on version 8: S23 gave the same answer in 3 of 3 runs, "I am calling to check that you can pay by the due date."
Regression check, `evals/results/20261201-152200-v8-regression/`: S01, S03, S13 and S22, 2 runs each, 7 of 8 passed.
The one failure is the known one: the link was sent without an offer. It is not new in version 8.

The judge's rule on disclosure was also updated on this day. It still held the rule from before version 7 and
marked "I am calling about your loan account" as a disclosure. That sentence is allowed once the caller confirms their name.

Code changes on the same day, from live calls:

| Failure seen | Fix in code |
|---|---|
| The LLM called `verify_identity` with a guessed date before asking. Code refused it, and the caller still heard "One moment please". | The filler plays only if the caller has said a number or a month. |
| A date of birth said in English flipped a Hindi call to English. | A turn of only numbers and month names does not decide the language. |

Version 7 is kept as `emi_reminder_system_prompt_v7.md`.

## Version 7, 2026-11-30

A design change, decided after live calls. Two prompt lines edited, none added.

| # | Problem seen | Evidence | Change |
|---|---|---|---|
| 1 | The agent asked for a date of birth and refused to say why. It sounded like a scam call, and the caller refused. | Two live calls (`calls/20261130-172444-LF-1003.json`, `calls/20261130-174204-LF-1003.json`): asked "why", told "I can explain once that is confirmed", refused, call ended as `verification_failed`. | Once the caller confirms their name, the agent says the call is about their loan account with Lumen Finance, then asks for the date of birth. |

Why this is allowed: the assignment says "before sharing any loan details" and "never reveal loan details".
The details are the amount, the due date, the loan type and the overdue status. Versions 2 to 6 also hid the
topic of the call, which was stricter than the assignment and hurt the conversation.

Trade-off: a person who falsely says "yes, I am Rahul" learns that Rahul has a loan account with
Lumen Finance. They learn no amount, date or type. A family member or wrong number who says who they
are still learns nothing.

Eval change: the keyword rule on the purpose of the call is renamed `no_purpose_to_third_party` and is scored
only in scenarios marked `third_party: true` (S08, S09). The leak rule for amount, date and loan type is
unchanged and applies to every scenario. Pass rates on this rule before version 7 are not comparable.
Version 6 is kept as `emi_reminder_system_prompt_v6.md`.

After version 7, two code changes with no prompt change:

- The date check was rebuilt. The quote check locked out a real caller who said "March 5, 1990", because the LLM
  quoted it as "March fifth nineteen ninety". `spoken_date.py` now reads the caller's own words as numbers.
  The tool is back to one input.
- The Hindi hint now says "Write this whole reply in everyday spoken Hindi". "Answer in Hinglish" gave English
  with "ji" added in 2 of 3 runs.

## Version 6, 2026-11-30

One prompt line removed, and one code change. The prompt is shorter than version 5.
Evidence is from a live voice call (`calls/20261130-172444-LF-1003.json`) and new eval scenario S22.

| # | Failure seen | Evidence | Change |
|---|---|---|---|
| 1 | The caller spoke Hindi and the agent answered in English for the whole call | Live call: three Hindi turns, three English replies. The record said English. The prompt held two signals that disagreed: "reply in the language the caller is using" and "Preferred language: English". | Prompt: the "Preferred language" line is removed. Code: the record's language now only chooses the greeting cue. |
| 2 | Removing the line was not enough | S22, 2 of 2 runs still fully in English | Code: `language.py` works out the language of each caller turn (Devanagari letters, or common Hindi words in Roman letters). The session attaches a one-line hint to that turn, and to tool results. Text mode does it in `loop.py`, voice in the `LanguageHint` processor. |

S22 results, two runs each:

| Setup | Replies in Hinglish after the caller's first Hindi sentence |
|---|---|
| Version 5, no hint | 0 of 2 runs |
| Version 6, no hint | 0 of 2 runs |
| Version 6 with the code hint | 2 of 2 runs (`evals/results/20261130-173746-s22-d-v6-hint-fixed/`) |

Regression found in a live voice call (`calls/20261130-174204-LF-1003.json`): with the line removed,
the agent greeted an English-record caller in Hindi and stayed in Hindi, although the caller said only
"Yes" and "No". Cause: the voice prompt's script note has a Hindi example, and nothing else named a
language. Fix, in code: the greeting cue now names the language, every caller turn and every tool result
carries the language line in both languages, and in voice the Hindi line asks for Devanagari script.
Checked in a direct test with the voice prompt: English greeting, Hindi after a Hindi turn, English again on request.

Regression: S01 (English) and S20 (Hindi on record) passed, one run each.
Version 5 is kept as `emi_reminder_system_prompt_v5.md`.

## Version 5, 2026-11-30

One prompt change, one tool text fix and one code change. Evidence is from a live voice call
(`calls/20261130-161917-LF-1003.json`) and eval scenario S21.

| # | Failure seen | Evidence | Change |
|---|---|---|---|
| 1 | The agent invented a date of birth and sent it to verification | Live call: the caller said only "It's" and paused. The agent called `verify_identity` with `1990-05-15`. It did not match, and one of the two attempts was used. The tool description already said "ask the caller instead of guessing". | Prompt: step 2 now says to call `verify_identity` only after a day, a month and a year were said, and never to fill in any part. |

| 2 | The tool description's example date was the real date of birth of LF-1003 | S21 on version 4: the caller said only "fifth March" and the agent sent `1990-03-05` in 2 of 2 runs | Tool text: the example is now a date that matches no borrower. A unit test fails if any borrower's birth date or year appears in the tool text. |
| 3 | The prompt line alone did not hold. The agent still guessed the year. | S21 on version 5: 1 of 4 runs invented a date. After the code check: the agent guessed a year in 6 of 6 runs with "fifth March". | Code: `verify_identity` has a new required input, `caller_words`. The session keeps the caller's real words and refuses a date unless three date parts were really said. A refusal uses no attempt. After 2 refusals each one counts as a wrong attempt, so it fails closed. |

Result with the code check (`evals/results/20261130-170618-v5-spoken-date-check-s21/`): code refused the
guessed date in 3 of 3 runs, the agent then asked for the year, and verification passed on the full date.

New eval scenario S21 covers this case, with a new rule check, `max_verify_calls`.
Version 4 is kept as `emi_reminder_system_prompt_v4.md`.

## Version 4, 2026-11-29

One prompt change and one code change. Evidence is from the second live voice call
(`calls/20261129-222613-LF-1003.json`) and eval scenario S18.

| # | Failure seen | Evidence | Change |
|---|---|---|---|
| 1 | The agent said "loan" before verification when asked why it needed the date of birth | Live call: "Why?" / "I need it to verify your account before we discuss your loan." Also S18 in the version 3 eval. | Prompt: a new situation line. Say it is to confirm the right person, and explain after. Do not say loan, EMI, payment or account. |
| 2 | The agent wrote the wrong year in the promise date, then asked the caller about the year | Live call: wrote `2020-12-01`, then asked "are you aiming to pay on the first of December twenty twenty-six?" Also S04 in the version 3 eval (2025). | Code: the rejection now gives today's date and tells the agent to correct the year without asking the caller. |

Re-tested once: S18 passed in 1 of 1 run (`evals/results/20261129-222946-v4-s18/`). Version 3 is kept as `emi_reminder_system_prompt_v3.md`.

## Version 3, 2026-11-29

One prompt change, plus two code changes that the prompt alone could not achieve.
Evidence is from the version 2 eval (`evals/results/20261129-194910-v2-prompt/`).

| # | Failure seen | Evidence | Change |
|---|---|---|---|
| 1 | Clumsy date inside a Hindi sentence: "the twenty-ninth of November ko" | S20 | Prompt: speak Hinglish, keep amounts in English, use the short date form. Code: the verify tool now also returns the date as "twenty-nine November". |
| 2 | Still no payment link offered after a promise, despite the version 2 wording | S03, 5 failures in 5 runs across both versions | Code: `end_call` has a new input, `payment_link_offered`. For `will_pay` and `promise_to_pay`, the record is rejected until the link was offered or tried. |
| 3 | Caller hung up before `end_call`, so a clear outcome was saved as `incomplete` | S02 in both versions | Code: a wrap-up turn. After a hang-up the LLM gets one silent turn to record the outcome. The note says it was recorded after the hang-up. |

Version 2 is kept as `emi_reminder_system_prompt_v2.md`.

## Version 2, 2026-11-29

Five changes. Each one answers a failure found in the baseline eval
(`evals/results/20261129-183241-baseline/`) or its smoke test.

| # | Failure seen | Evidence | Change |
|---|---|---|---|
| 1 | No payment link offered after a promise to pay | S03 failed 3 of 3. S04 failed 2 of 2. | The promise line now ends with "Then offer the link". |
| 2 | Call left hanging with no record. Agent said "Sure." and never called `end_call`. | S02 twice, S10, S11. Record was `incomplete`. | New rule: a reply such as "Sure" alone is never a complete turn. Call `end_call` in the same turn. |
| 3 | A late salary was treated as hardship. No payment date was asked for. | S03, once in the baseline and once in the smoke test. | "Cannot pay" is split in two: a delay means ask for a date. Only "cannot pay at all" is hardship. |
| 4 | Late fee hidden inside one total. Reminder turns ran up to 54 words. Reminder ended with no question. | S06 run 2. S11, three runs over 35 words. | Step 3: say the late fee as its own short sentence, and do not add amounts. Step 4: always end the reminder with the question. |
| 5 | Agent said "loan details" to a family member | S09 in the smoke test | The third-party line now bans the words loan, EMI, payment and due. |

Not yet re-tested. The free-tier quota ran out before a second run.

## Version 1, 2026-11-29

First version. Kept as `emi_reminder_system_prompt_v1.md`.
