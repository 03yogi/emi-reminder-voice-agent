# Design Discussion

Living document. Every decision gets a row. Last updated: 2026-11-29.

## Decision log

| # | Topic | Choice | Status |
|---|---|---|---|
| D1 | Voice framework | Pipecat, version 1.17.0 | Decided |
| D2 | Pipeline style | Cascaded: STT, then LLM, then TTS | Decided |
| D3 | Call channel | Browser call on a laptop over WebRTC. No telephony, no SIP. | Decided |
| D4 | Verification factor | Name confirmation, then date of birth. Four attempts (was two until 2026-12-01). Set by `MAX_VERIFY_ATTEMPTS`. | Decided |
| D5 | Verification guardrail | Enforced in code. The LLM gets loan details only after the check passes. | Decided, built |
| D6 | Spoken numbers and dates | Code converts them to words. Indian units: lakh, crore. | Decided, built |
| D7 | Outcome record | Code builds it. The LLM proposes, code validates and overrides. | Decided, built |
| D8 | Eval level | Text-level. Voice-level evals are out of scope. | Decided |
| D9 | STT and TTS vendors | Deepgram `nova-3` multilingual for STT. ElevenLabs `eleven_flash_v2_5` for TTS. Sarvam `bulbul` is the TTS fallback. One line in `config.py` switches either. | Decided. Built, not yet heard. |
| D10 | Source of ideas | General concepts only. No code or files from any employer. | Decided |
| D11 | Conversation structure | One prompt with three tools, plus a code gate. No state machine. | Decided, built |
| D12 | Architecture | Two layers: a generic voice layer and a separate conversational agent | Decided |
| D13 | Agent persona | Named "Asha". Says it is an automated assistant if asked. | Decided |
| D14 | Lender name before verification | Says "Lumen Finance". Never the purpose or any loan detail. | Decided |
| D15 | Outbound behaviour | The agent speaks first when the call connects | Decided, built |
| D16 | Timeline | Two days. Core only, plus basic Hindi switching. | Decided |
| D17 | Build order | Text agent, then evals, then voice layer | Decided |
| D18 | Verification always needs both | Name confirmation and date of birth | Decided |
| D19 | Failed verification wording | The agent never says which part was wrong | Decided, built |
| D20 | Caller refuses date of birth | The agent explains why once. Then `verification_failed`. | Decided |
| D21 | Far-away promise date | The agent says "I have noted that". Never "approved". | Decided |
| D22 | Callback time | Optional `callback_time` field. Kept only for callback, third-party, hardship and dispute outcomes. | Decided, built |
| D23 | Payment link failure | No retry. Apology, and the team will send it. | Decided, built |
| D24 | End of call order | `end_call` saves first, then the goodbye, then hang-up | Decided, built |
| D25 | LLM vendor | Google Gemini | Decided |
| D26 | LLM model | `gemini-3.5-flash-lite`, thinking level `minimal` | Decided for now |
| D27 | LLM connection in text mode | Google's official SDK, `google-genai`. No agent framework. | Decided, built |
| D28 | Settings | One `config.py`. Safety rules are not settings. | Decided, built |
| D29 | Call limits | 25 agent turns, 3 tool rounds per turn, 1 LLM retry | Decided, built |
| D30 | Call logs | One file per call in `calls/`, plus the outcome line in `outcomes/` | Decided, built |
| D31 | Tools defined once | Neutral shape in `tools.py`. Each mode converts it. | Decided, built |
| D32 | Hang-up without a record | A wrap-up turn: the LLM gets one silent turn to record the outcome | Decided, built |
| D33 | Payment link offer | A checklist input on `end_call`. Code rejects a paying outcome until the link was offered. | Decided, built |
| D34 | Hindi style | Everyday Hinglish. Amounts in English words. Short date form: "twenty-nine November". | Decided, built |
| D35 | Eval size | 22 scenarios, 3 runs each. S21 and S22 were added from live-call failures. | Decided |
| D36 | Prompt versions | Each version is kept in `prompts/` with a changelog | Decided, built |
| D37 | Guessed date of birth | Code checks the date the LLM sends against the caller's own words: day, month and year must each have been said (`spoken_date.py`). A refusal uses no attempt. After two refusals it counts as a wrong attempt. | Decided, built |
| D38 | Language | The record's language chooses the greeting only. After that, code detects the language of each caller turn and attaches a one-line instruction to that turn and to tool results (`language.py`). The prompt has no "preferred language" line. | Decided, built |
| D39 | Topic of the call | Once the caller confirms their name, the agent says the call is about their loan account. Amount, due date, loan type and overdue status stay hidden until verification. A third party is told nothing. | Decided, built |
| D40 | Voice safety nets | The 25-turn limit, the LLM-failure lines and a goodbye from code after `end_call` are wired into the voice layer, the same as text mode. | Decided, built |
| D41 | Latency for short answers | A second observer measures turns the VAD missed, from the final transcript. Kept in a separate list from the full measurement. | Decided, built |

## Why these choices

**D1 Pipecat.** Industry uses two open-source frameworks most: Pipecat and LiveKit Agents. Pipecat runs fully on a laptop with no extra server. It supplies the transport, VAD, endpointing, barge-in, streaming and vendor connectors. We supply the agent.

**D2 Cascaded pipeline.** Each reply exists as text before the caller hears it. Code can gate what the LLM knows. The same text logic runs in the evals. Speech-to-speech models respond faster but are harder to gate and to test.

**D3 No SIP.** The assignment says real telephony is not required. In production only the transport changes. The agent, tools and evals stay the same.

**D4 Date of birth.** We call the borrower on the registered number. Asking for its last 4 digits proves little. We do not read the date back, because that would reveal it. A second attempt covers mishearing.

**D5 Gate in code.** Before verification the prompt holds only the name and language. Loan details arrive as the result of a successful `verify_identity` call. The LLM cannot leak what it does not have. Audio streams before a reply is complete, so a check after the reply would be too late. Eval result: no loan detail leaked in any run.

**D7 Outcome built in code.** `verified` and `payment_link_sent` come from session state. Escalation is forced on for hardship and dispute. A promise needs a valid date. Eval evidence: code caught a wrong year, 2025 for 2026.

**D9 Deepgram and ElevenLabs.** Checked in each vendor's docs on 2026-11-29. Deepgram `nova-3` with `language=multi` covers Hindi and English in one stream, and gives $200 free credit with no card. ElevenLabs has the best-known voice quality, lists Hindi on `eleven_flash_v2_5`, and states a latency near 75 to 100 ms. The call sound is 55% of the grade, so voice quality decides. Its free tier is about 20,000 characters a month on Flash, roughly 30 to 35 calls. Sarvam is the fallback: its TTS docs are the only ones that name Hindi-English code-mixing, but it states no latency figure. Deepgram's own TTS has no Hindi.

**D11 One prompt.** The call is short. Real borrowers jump ahead. One prompt adapts. A state machine is more predictable but can feel rigid. It stays the fallback if evals show the agent losing the flow.

**D12 Two layers.** The voice layer does not know what an EMI is. The agent does not know what audio is. The evals run the real agent in text. A new agent can reuse the voice layer. We build a clean boundary only, with no plugin system.

**D19 Failure wording.** Saying "wrong date of birth" tells a stranger they were close.

**D21 Promise dates.** Approving a date is a promise about fees and terms. Noting a date is honest.

**D25 and D26 Gemini Flash-Lite.** The free tier allowed development without payment. Measured on the free tier: `gemini-3.6-flash` allows 5 requests a minute and 20 a day, which cannot complete one call. `gemini-3.5-flash-lite` allows 500 a day and replies in about 1.1 seconds. Pipecat has a Gemini connector, so the same model serves voice.

**D27 No agent framework.** Our turn loop is small and you must be able to explain it. Pipecat already runs the loop in voice. A second engine would add confusion.

**D28 Settings.** Tuning values are settings. The gate, forced escalation and record checks are not. A setting must not be able to switch safety off.

**D32 Wrap-up turn.** Callers often leave without waiting for a goodbye. Before this, a clear "I already paid" was saved as `incomplete`. Contact centres call this after-call work.

**D33 Checklist input.** Three prompt wordings did not make the agent offer the link after a promise: 5 failures in 5 runs. One code check fixed it on the first run. Lesson: the prompt asks, code enforces.

**D34 Hinglish.** Most real calls mix Hindi and English. People say amounts in English inside a Hindi sentence. "The twenty-ninth of November ko" was clumsy, so the tool also returns "twenty-nine November".

## The contract between the two layers

| # | The agent provides | For the EMI agent |
|---|---|---|
| 1 | A system prompt | `prompts/emi_reminder_system_prompt.md`, filled by `prompt.py` |
| 2 | Tools and the code behind each | `tools.py` and `session.py` |
| 3 | An opening instruction | The opening cue in `loop.py` |
| 4 | An end-of-call action | `end_call`, and the wrap-up turn on a hang-up |

## Folder layout

```
config.py                  all settings
chat.py                    terminal chat
call_log.py                saves one file per call
agents/emi_reminder/       borrowers, speech, outcome, session, tools, prompt, loop
llm/gemini.py              the only file that knows the Gemini SDK
prompts/                   prompt v1, v2, v3 (current) and the changelog
evals/                     scenarios, borrower simulator, scoring, judge, runner, results
data/borrowers.json        eight mock borrowers
tests/                     87 unit tests
bot.py                     starts the voice agent for a browser call
voice/                     Pipecat pipeline (call.py) and vendor services (services.py)
docs/                      this folder
```

## Options considered

| Option | Why not chosen |
|---|---|
| LiveKit Agents | Equal quality. Needs a LiveKit server or cloud account. |
| Vapi, Retell | Fast to a good call. Little of our own design to explain. |
| Speech-to-speech model | Harder to gate output and to eval |
| Own audio plumbing | Days of work on infrastructure the assignment does not grade |
| State machine (Pipecat Flows) | More rigid and more code. Kept as a fallback. |
| Multi-agent | Too much for one short call |
| SIP telephony | Not required. Only the transport would change. |
| OpenAI for the LLM | Works, and is Pipecat's quickstart default. Gemini's free tier let us start without payment. |
| LangChain or another agent framework | Hides the turn loop |

## Open questions

| # | Question | Needed for |
|---|---|---|
| Q1 | Does ElevenLabs read a Hinglish sentence well in one voice? No vendor's docs show a tested example. Decide by ear. Fallback: Sarvam `bulbul`. | Voice tuning |
| Q2 | Enable billing on the Google project? A full eval run needs about 1,000 requests. The free tier gives 500 a day. | Full eval run, voice calls |
| Q3 | S18: the agent says "loan details" before verification when the caller mentions the loan first. Tighten the prompt, or accept and document? | Final report |
| Q4 | Hindi script in voice is set to Devanagari, the script the TTS models are trained on. Confirm by ear. Setting: `HINDI_SCRIPT_IN_VOICE`. | Voice tuning |
| Q7 | The TTS language is fixed at call start from the borrower's preferred language. Does a mid-call switch still sound right? | Voice tuning |
| Q5 | What did the prior project use: pipeline or speech-to-speech, and which vendors? | Interview story |
| Q6 | Three API keys were pasted in chat. Delete them in Google AI Studio after submission. | Security |
