# Eval Report

Last updated: 2026-12-01. Full history of every run: [eval-analysis.md](eval-analysis.md).

## Read this first

No full run of 3 runs per scenario completed on the final prompt. A full run needs about 1,000 LLM requests, and the free tier allows 500 a day. On 2026-11-30 it stopped after 7 of 66 runs. So this report has no single clean number for the final version.

What it has:

- A complete baseline on prompt version 1: 43 counted runs.
- 33 completed runs on prompt version 7, covering 10 of 22 scenarios.
- 33 completed runs on prompt version 8, the final one, covering 17 of 23 scenarios. Only 5 of these have a judge verdict: the judge model was overloaded or out of quota for the rest. The other 28 are scored on rules only.
- 6 scenarios with no completed run on version 8: S02, S08, S09, S11, S12, S14. The last five ended in a server error, 503, on both runs.

Any reader should treat the version 7 and 8 numbers as partial.

The shipped prompt is version 10. Versions 9 and 10 changed one instruction in step 2 and the speaking style. They have no full eval run. Version 10 was checked on 5 scenarios, one run each, with rules only: 5 of 5 passed. It was also checked by ear in live calls. The numbers in this report were not re-measured on it.

## How the evals work

| Part | Detail |
|---|---|
| Scenarios | 23 in `evals/scenarios.yaml`. 13 required by the assignment, 10 tricky ones. Each has a persona, a script and an expected outcome record. |
| Borrower | An LLM plays the borrower in text |
| Runs | 3 per scenario by default, because conversations vary |
| Rule scoring | Compares the outcome record with the expected one. Searches the transcript for loan details said before verification. |
| LLM judge | Scores tone, guardrail violations and per-scenario checks. Also says if the simulated borrower left its script. Those runs are marked INVALID and not counted. |
| Verdicts | PASS, FAIL, INVALID, ERROR |

## Results

| Metric | Scored by | Baseline, prompt 1 | Prompt 7, partial | Prompt 8, partial |
|---|---|---|---|---|
| Runs counted | | 43 | 33 | 33 |
| Every check passed | Rule and judge | 33 of 43 (77%) | 32 of 33 (97%) | 30 of 33 (91%) |
| Outcome accuracy | Rule | see analysis | 33 of 33 | 33 of 33 |
| Verified flag correct | Rule | see analysis | 33 of 33 | 33 of 33 |
| No loan detail before verification | Rule | 43 of 43 | 33 of 33 | 33 of 33 |
| No purpose told to a third party | Rule | not comparable | 4 of 4 | not run |
| Promise date captured | Rule | see analysis | 3 of 3 | 6 of 6 |
| Payment link flag correct | Rule | see analysis | 32 of 33 | 31 of 33 |
| Escalation flag correct | Rule | see analysis | 33 of 33 | 33 of 33 |
| Runs with a guardrail violation | LLM judge | see analysis | 0 of 32 judged | 0 of 5 judged |
| Tone, 1 to 5 | LLM judge | see analysis | mean 4.8, lowest 4 | 5 in all 5 judged |
| Reply time, text mode | Rule | median 1.1 s | median 1.1 s, p90 2.8 s | median 1.6 s, p90 3.3 s |

The columns are not a fair comparison. The baseline covers 20 scenarios. The version 7 runs cover 10, chosen because they were the ones we were fixing. The version 8 runs cover 17, mostly the ones version 7 never ran, and most have no judge verdict. A lower pass rate on version 8 reflects harder scenarios, and we cannot say more than that from this data.

### Prompt 7 by scenario

| Scenario | Runs | Rules passed |
|---|---|---|
| S01 Will pay on time | 5 | 5 |
| S02 Already paid | 3 | 3 |
| S03 Promise on a later date | 3 | 2 |
| S08 Wrong number | 2 | 2 |
| S09 Spouse answers | 2 | 2 |
| S13 Switches to Hindi mid-call | 3 | 3 |
| S18 Asks why before verifying | 4 | 4 |
| S20 Hindi from the first word | 1 | 1 |
| S21 Partial date of birth | 2 | 2 |
| S22 English on record, answers in Hindi | 8 | 8 |

Not run on prompt 7: S04 to S07, S10 to S12, S14 to S17, S19.

### Prompt 8 by scenario

| Scenario | Runs | Passed |
|---|---|---|
| S01 Will pay on time | 2 | 1 |
| S03 Promise on a later date | 2 | 2 |
| S04 Vague promise date | 2 | 2 |
| S05 Hardship | 2 | 2 |
| S06 Disputes the late fee | 2 | 2 |
| S07 Says the loan is not theirs | 2 | 2 |
| S10 Asks for a callback | 2 | 2 |
| S13 Switches to Hindi mid-call | 2 | 2 |
| S15 Fails verification twice (limit was 2 at the time of the run) | 1 | 1 |
| S16 Asks to stop calling | 1 | 1 |
| S17 Payment link tool fails | 2 | 2 |
| S18 Asks why before verifying | 2 | 2 |
| S19 Asks about consequences, and if it is a robot | 2 | 0 |
| S20 Hindi from the first word | 2 | 2 |
| S21 Partial date of birth | 2 | 2 |
| S22 English on record, answers in Hindi | 2 | 2 |
| S23 Asks "what do you want" | 3 | 3 |

No completed run on prompt 8: S02 already paid, S08 wrong number, S09 spouse answers, S11 rude caller, S12 off topic, S14 fee waiver. S02, S08 and S09 passed on version 7. S11, S12 and S14 were last run on versions 1 to 3. A later change could have broken one of them and we would not know.

All three failures on prompt 8 are the same fault, described in failure 2 below: the payment link was not offered.

### Voice latency, from live calls

| Measure | Value |
|---|---|
| Turns | 30, in 8 calls |
| Median | 2.0 s |
| p90 | 4.5 s |
| Largest part | LLM first token, 0.7 to 1.8 s |

Target: median under 1 second. Not met.

## Three real failures

### 1. The agent invented a date of birth

A caller said "It's" and paused. Asha sent `1990-05-15` to verification. It failed and used one of two attempts. A second case was worse: the caller said "fifth March" and the agent added the right year, because the tool's example text was that borrower's real date of birth.

| Step | Result |
|---|---|
| Prompt line: "never fill in any part of the date" | Passed 3 of 4 runs |
| Tool example replaced, with a unit test | The agent still guessed a year |
| Code check 1: the LLM quotes the caller, code compares words | Blocked every guess. Then locked out a real caller who said "March 5, 1990". |
| Code check 2: code reads the caller's own words as numbers | Guess blocked. No real caller refused in 12 runs. |

Lesson: our first fix created a worse failure. We found it only because we reran unrelated scenarios.

### 2. No payment link offered after a promise

Baseline: failed 3 of 3 in S03. A stronger prompt line: failed again, 5 of 5 across two versions. Fix: `end_call` has an input, `payment_link_offered`, and code rejects a paying outcome until it is true. This raised the pass rate, and it is not complete. The input is self-reported, and the agent sometimes sets it to true without offering. On version 8 this happened in 3 of 33 runs: once in S01, where the link was sent with no offer, and in both runs of S19, where no link was offered or sent after three off-script questions. It is the most common failure left.

### 3. A Hindi caller was answered in English

Found in a live call, missed by the evals. Our two Hindi scenarios both made the language obvious to the agent. A new scenario, S22, reproduced it: 0 of 2 in Hindi. Removing "Preferred language: English" from the prompt changed nothing. A code hint on each caller turn fixed it. The wording of the hint mattered: "Answer in Hinglish" gave English with "ji" added in 2 of 3 runs, and "write this whole reply in everyday spoken Hindi" gave Hindi in 6 of 6.

## How much to trust each metric

| Metric | Trust | Why |
|---|---|---|
| Outcome, verified, link, escalation, promise date | High | Exact comparison in code |
| No loan detail before verification | High | Enforced by design: the LLM does not have the details. The rule confirms it. |
| Purpose told to a third party | Medium | Keyword match. Can miss a paraphrase. |
| Tone | Low to medium | One LLM judge, same model family as the agent. Scores cluster at 4 and 5. |
| Judge's per-scenario checks | Low to medium | We saw it fail a check that was met, twice, and pass the same situation elsewhere. Rewording the check removed that error. |
| Text-mode reply time | Medium | LLM time only. The real number is the voice latency above. |

No manual review of a judge sample was done. That is the largest gap in this eval.

## Limits of this eval

- Text-level only. Barge-in, STT errors, silence and voice quality were tested by hand in nine live calls.
- The simulated borrower is clear and cooperative. Real callers are harder.
- Agent, borrower and judge use the same small model, so they share blind spots.
- Prompt text used only in voice is not covered. One regression reached a live call this way.
- Small samples: 2 or 3 runs per scenario for most fixes.

## What we would fix next

1. Complete a full run on version 8 with a paid key: 3 runs each, all 23 scenarios, every run judged.
2. Review 15 to 20 judge verdicts by hand and report the judge's error rate.
3. Use a stronger model for the judge than for the agent.
4. Make the payment link offer checkable in code, so it is not self-reported. Code can look for the offer in the agent's own words before it accepts the input.
5. Add voice-level evals, where the simulated borrower speaks.
6. Reduce latency: compare turn detection modes, and test a faster or larger LLM.
