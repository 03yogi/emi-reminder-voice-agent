# Lumen Finance EMI Reminder Voice Agent

Asha is a voice agent that calls a borrower about an upcoming or overdue EMI. She confirms who she is speaking to, gives the reminder, finds out what the borrower plans to do, offers a payment link, and saves a structured outcome. She speaks English and Hinglish.

This is a take-home assignment. It runs on a laptop, with a browser as the phone.

## Demo

Three calls, 4.8 minutes in total. Each call is a browser talking to the agent on a laptop.

| # | Call | What it shows | Recording |
|---|---|---|---|
| 1 | Happy path, English | Identity check on the first try. A question about the options. A promise for the fourth of December, read back with the weekday. Payment link offered and sent. Every reply in under 2 seconds. | [Loom, 1.3 minutes](https://www.loom.com/share/c7a104208c3345138208501ce8137e06) |
| 2 | Difficult borrower, English then Hindi | A partial date of birth, then a wrong one, then the right one. The agent never says which part was wrong. The caller switches to Hindi and says there is no money right now. The agent follows in Hindi, asks for a date, and saves a promise. | [Loom, 1.9 minutes](https://www.loom.com/share/98c3bfaa25624e42bb6d6025162e2c8e) |
| 3 | Hardship, English then Hindi | A wrong date of birth, then the right one. The caller cannot pay and has no plan. No pressure, no payment link, escalation to a specialist. Recorded on an earlier prompt version, so the wording is stiffer. | [Loom, 1.6 minutes](https://www.loom.com/share/7b34ef7331cc45198ab488abb84dd8f5) |

One fault is visible in call 2: the agent sends the payment link without asking first. It is failure 2 in the [eval report](docs/eval-report.md), with the planned fix under "What we would fix next".

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env          # then add your keys
```

| Key | Needed for | Where |
|---|---|---|
| `GEMINI_API_KEY` | Everything | aistudio.google.com/apikey |
| `DEEPGRAM_API_KEY` | Voice call | deepgram.com |
| `ELEVENLABS_API_KEY` | Voice call | elevenlabs.io |

```bash
.venv/bin/python -m unittest discover -s tests     # 120 unit tests. No key needed.
.venv/bin/python chat.py                           # talk to Asha in text
.venv/bin/python chat.py --list                    # the eight mock borrowers
.venv/bin/python bot.py                            # voice call
```

For a voice call, open `http://localhost:7860/client`, click Connect and allow the microphone. Asha speaks first. Use headphones. The default borrower is Rahul Sharma, date of birth 5 March 1990. Choose another with `BORROWER_ID=LF-1004 .venv/bin/python bot.py`.

## Run the evals

```bash
.venv/bin/python -m evals.run                         # 23 scenarios, 3 runs each
.venv/bin/python -m evals.run --only S03,S09 --runs 2 # a subset
```

An LLM plays the borrower in text. Each run is scored by rules and by an LLM judge. Results go to `evals/results/<time>-<label>/` as a report and one transcript per run.

## How the conversation is structured

One system prompt, three tools, and one session object that holds the facts.

| Step | What Asha does | Tool |
|---|---|---|
| 1 | Greets and asks if she is speaking with the borrower | |
| 2 | Says the call is about their loan account, and asks for the date of birth | `verify_identity` |
| 3 | States the loan type, EMI amount and due date | |
| 4 | Asks what the borrower plans to do | |
| 5 | Responds: promise, hardship, dispute, callback and others | |
| 6 | Offers a payment link | `send_payment_link` |
| 7 | Saves the outcome, then says goodbye | `end_call` |

The prompt is in `prompts/emi_reminder_system_prompt.md`. Every version is kept, and `prompts/CHANGELOG.md` gives the failure and the evidence behind each change.

## Architecture

```
voice/      Pipecat pipeline: WebRTC -> VAD -> Deepgram STT -> Gemini -> ElevenLabs TTS
agents/     The EMI agent. No Pipecat import. Prompt, tools, session, rules.
llm/        Gemini client for text mode
evals/      Scenarios, simulated borrower, rule scoring, LLM judge, runner
data/       Eight mock borrowers
config.py   Every tuning value
```

The voice layer and the agent are separate. Text chat, evals and voice calls all drive the same prompt, tools and `CallSession`. A second agent can be added under `agents/` without changing `voice/`.

## Key design decisions

**1. The prompt describes behaviour. Code enforces facts.** This is the main lesson of the project. Each rule below started as a prompt line, failed in an eval or a live call, and now lives in code.

| Rule | Why the prompt alone failed | Code that enforces it |
|---|---|---|
| No loan details before verification | Never trusted to the prompt | The LLM does not have the details. They arrive only in the `verified` tool result. |
| Offer a payment link after a promise | Failed 5 of 5 runs across two prompt versions | `end_call` is rejected until the link was offered or tried |
| Escalate hardship and disputes | | Forced in `outcome.py`, whatever the LLM sends |
| A promise date must be valid | The LLM wrote the wrong year | Past dates are rejected, with today's date in the message |
| Do not guess a date of birth | The LLM heard "fifth March" and added a year, in 6 of 6 runs | Code checks the day, month and year against the caller's own words |
| Follow the caller's language | The LLM stayed in English for a Hindi caller | Code detects the language of each turn and tells the LLM |
| Every call leaves a record | Calls were left hanging | A wrap-up turn after a hang-up, and an `incomplete` record as the last resort |

**2. What counts as a loan detail.** The assignment says "never reveal loan details" before verification. We treat the amount, due date, loan type and overdue status as details. The topic of the call is not hidden from the borrower. Once the caller confirms their name, Asha says she is calling about their loan account, then asks for the date of birth. An earlier version hid the topic too. In live calls it sounded like a scam, and the caller refused. The trade-off: a person who falsely claims to be the borrower learns that a loan account exists, and nothing more. A family member or wrong number learns nothing.

**3. Verification fails closed.** Four wrong dates of birth lock the call. The limit is `MAX_VERIFY_ATTEMPTS` in `config.py`. Asha says she could not verify and suggests contacting support. She never says which part was wrong.

**4. No dead air.** The payment link tool takes 2 to 3 seconds. Asha says "One moment, I am sending the payment link now" before the wait. If the tool fails, she apologises and says the team will send it.

**5. Numbers are spoken as words.** Code turns 12500 into "twelve thousand five hundred rupees" and a date into "the fifth of December". The LLM never sees digits for amounts.

All 36 decisions with reasons are in `docs/00-design-discussion.md`.

## Tech choices

| Part | Choice | Why | Trade-off seen |
|---|---|---|---|
| Framework | Pipecat 1.17 | Open source. Gives streaming, barge-in, turn detection and vendor switching. | Many moving parts to tune |
| Transport | Browser WebRTC | No telephony account. Enough for a demo. | Not a phone line |
| STT | Deepgram `nova-3`, `multi` | Hindi and English in one stream | Heard "nineteen ninety" as "nineteen nineteen" once |
| LLM | Gemini Flash-Lite, minimal thinking | Fast first token, free tier | Ignores prompt rules more often than a larger model would. This drove decision 1. |
| TTS | ElevenLabs `eleven_flash_v2_5` | Low latency, one voice for both languages | Reads Hindi well only in Devanagari script |
| Turn detection | Smart Turn v3 | Does not cut the caller off in a mid-sentence pause | Slow on some one-word answers, up to 2.9 seconds |

## Results

Eval numbers and the three main failures are in [docs/eval-report.md](docs/eval-report.md). The full history of every run is in [docs/eval-analysis.md](docs/eval-analysis.md).

Voice latency, measured in live calls from the end of caller speech to the first agent audio:

| Measure | Value |
|---|---|
| Turns measured | 30, across 8 calls |
| Median | 2.0 seconds |
| p90 | 4.5 seconds |
| Typical turn with no tool | 1.3 to 1.8 seconds |
| Largest part | LLM first token: 0.7 to 1.8 seconds |

Our target was a median under 1 second. We did not meet it.

What we did to reduce latency: streaming at every stage, minimal thinking on the LLM, the low-latency TTS model, short first sentences, and a spoken filler before a slow tool.

## Known limits

| Limit | Detail |
|---|---|
| Latency | Median 2.0 seconds. The LLM is the largest part. |
| Smart Turn on one-word answers | "Yes" and "No" sometimes wait 2 to 3 seconds |
| Evals are text-level | Barge-in, STT errors and voice quality are tested by hand only |
| The simulated borrower is cooperative | Real callers are harder |
| The LLM judge makes mistakes | We saw it fail a check that was met. Rule-based metrics are the ones to trust. |
| Hindi number words | The date check reads Hindi numbers 1 to 31 and round tens. A year said in rarer words is accepted without a full check. |
| Formal Hindi | Asha sometimes uses formal Hindi words where Hinglish was asked for |
| Lost short answers | With barge-in set to need one recognised word, a short answer can be transcribed just before the turn starts, and the turn then closes empty. Code now hands those words to the LLM, after a wait of about 5 seconds. The wait itself is not fixed. |
| Voice service failure | If the TTS vendor returns no audio, the fallback line also needs the TTS, so the caller hears silence. LLM failures have a spoken fallback. A second TTS vendor as a live fallback is not built. |
| Weak microphone signal | Laptop speakers and microphone without headphones give a weak signal. The VAD then does not fire, a short answer is never confirmed by the STT, and the turn is lost. Asha treats it as silence. Use headphones. |
| Mock tools | The payment link and the borrower data are mocks |

## What we would do next

1. Voice-level evals, where the simulated borrower speaks.
2. A stronger model as the judge, and a manual check of a sample of its verdicts.
3. Compare a larger LLM against Flash-Lite on quality and latency.
4. Tune or replace turn detection for one-word answers.
5. Real telephony, with voicemail detection.

## Documents

| Doc | Covers |
|---|---|
| `docs/00-design-discussion.md` | Every decision and its reason |
| `docs/hld.md` | The system in one picture |
| `docs/phase-1` to `phase-6` | One doc per build phase |
| `docs/eval-report.md` | Final results and failures |
| `docs/eval-analysis.md` | Every eval run, failure and fix |
| `prompts/CHANGELOG.md` | Ten prompt versions, with evidence |
