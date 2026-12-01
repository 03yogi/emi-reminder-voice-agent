# Phase 3: Voice Loop

Status: Done. Nine live browser calls made. Findings are at the end of this doc. Last updated: 2026-11-30.

Files: `bot.py` starts the server. `voice/call.py` is the pipeline. `voice/services.py` builds the vendor services. Settings are in `config.py` under "Voice layer".

Files added on 2026-11-30: `voice/latency.py` (latency for short answers) and the `LanguageHint` processor in `voice/call.py`.

## Goal

A browser call that sounds natural. This phase carries most of the 55% conversation weight.

## Learn first

| Concept | Status |
|---|---|
| Pipeline, streaming, VAD, endpointing, barge-in, latency (lessons 1 to 6) | Done |
| Pipecat frames, processors and pipelines (session B) | Done |
| Model selection for STT and TTS (session C) | Open |
| Tuning by ear (session F) | Open |

## Pipecat facts

Read from the Pipecat docs on 2026-11-29. Recheck exact import paths when writing the code.

| Fact | Value |
|---|---|
| Version | 1.17.0 |
| Python | 3.11 to 3.14. The laptop has 3.12. |
| Install | `pipecat-ai` with extras, such as `pipecat-ai[google]`, `pipecat-ai[webrtc]`, `pipecat-ai[silero]` |
| Local browser call | Small WebRTC transport. No account needed. |
| Test page | Run the bot, open `http://localhost:7860/client`, click Connect |
| Quickstart vendors | Deepgram, OpenAI, Cartesia |
| Gemini connector | `GoogleLLMService` in `pipecat.services.google.llm`. Default model `gemini-3.6-flash`. |

## The three building blocks

| Block | What it is |
|---|---|
| Frame | One packet: audio, text, or a signal. System frames, such as an interruption, jump the queue. |
| Processor | One worker. Takes frames in, pushes frames out. |
| Pipeline | The ordered list of processors |

## Our pipeline

```python
Pipeline([
    transport.input(),      # audio from the browser
    stt,                    # audio -> text
    user_aggregator,        # adds the borrower's turn to the message list. Decides when the turn is over.
    llm,                    # writes the reply or a tool request
    tts,                    # text -> audio
    transport.output(),     # audio to the browser
    assistant_aggregator,   # records what Asha said. Sits after the speaker, so it saves only what was spoken.
])
```

## Where each concept lives in Pipecat

| Concept | Pipecat piece | Our starting setting |
|---|---|---|
| Transport | Small WebRTC transport | Local browser call |
| VAD | Silero VAD, attached to the user aggregator | Start 0.2 s, stop 0.2 s (defaults) |
| Endpointing | Smart Turn v3 model. It is the default stop strategy. | Compare with a plain silence timer |
| Barge-in | On by default | Keep on |
| Backchannel ("haan haan") | Minimum-words start strategy | Try 2 or 3 words |
| Message list | `LLMContext` | Starts with no loan data |
| System prompt | `system_instruction` in the LLM settings | Our prompt from `prompt.py` |
| Tools | `FunctionSchema` for fixed value lists, with a handler each | Converted from `tools.py` |
| Filler during a tool | The handler pushes a "speak this" frame before the slow work | "One moment, I am sending the payment link now." |
| Agent speaks first | A "client connected" handler triggers the LLM | Outbound behaviour |
| Silence | `user_idle_timeout` and its idle event | About 6 seconds |
| End of call | An end frame queued after the goodbye | Hang up after the audio finishes |
| Latency | `enable_metrics`, and the user-to-bot latency observer | Median and p90 |

## How the agent plugs in

| Our agent provides | Goes into |
|---|---|
| System prompt, from `prompt.py` | `system_instruction` |
| Three tools, from `tools.py` | Function schemas on the context. Each handler calls `CallSession.call_tool`. |
| Opening instruction | The "client connected" handler |
| End-of-call action | The `end_call` handler, then the end frame |
| Hang-up handling | The "client disconnected" or "pipeline finished" event runs the wrap-up turn and saves the call log |

The agent code imports nothing from Pipecat. A thin adapter in `voice/` connects them.

## Things text mode does that voice must also do

| Behaviour in `loop.py` | In voice |
|---|---|
| Fallback line when the LLM is silent | Done. After `end_call`, code says goodbye if the LLM stays silent for 15 seconds. |
| Polite close when the LLM fails | Done. First error: "could you say that once more?". Second: a technical close. |
| 25-turn limit | Done. Voice closes right after the 25th agent reply. |
| Wrap-up turn after a hang-up | Done, on disconnect |
| Transcript with `verified` on each agent line | Read from the context at the end |
| Reply time per turn | From Pipecat's latency observer |

## Quality targets

| Area | Design | Target |
|---|---|---|
| Latency | Streaming at each stage. Short first sentence. Flash-Lite with minimal thinking. | Median under 1 second, p90 under 1.5 |
| Barge-in | VAD detects caller speech. TTS stops. Unspoken text is dropped from history. | Agent stops within 300 ms |
| Turn-taking | Smart turn detection, so pauses mid-sentence do not cut the caller off | No talk-over in the demo |
| Silence | Prompt after about 6 seconds. Then a polite close. | `no_response` outcome |
| Tool dead air | The link handler speaks a line before the 2 to 3 second wait | No gap over 1.5 seconds |
| Mishearing | One short re-ask | No full script repeat |
| Tool failure | Apology plus fallback | Call still closes cleanly |

Known from text mode: the LLM alone takes a median of 1.1 seconds. STT, TTS and endpointing add to that. The 1 second target needs streaming and a short first sentence to hold.

## Latency measurement

From the end of caller speech to the first agent audio. Each turn logs:

| Segment | From | To |
|---|---|---|
| Endpointing | Last caller audio | End of turn decided |
| STT | End of speech | Final transcript |
| LLM first token | Transcript | First token |
| TTS first audio | First sentence | First audio |

The report gives median and p90 per segment.

## Open points

| Point | Detail |
|---|---|
| STT vendor | Must handle Hindi, English and mixed speech in one stream. Sarvam lists hi-IN and en-IN. Deepgram's standard multilingual mode does not list Hindi. Its Flux multilingual model takes a Hindi hint. |
| TTS vendor | One voice for both languages. Sarvam lists Hindi and Indian English. Cartesia, ElevenLabs and Google are unchecked. |
| Script for Hindi | Devanagari or Roman, depending on the TTS voice |
| Date of birth | Hard for STT. Test with Indian-accent English and with Hindi number words. |
| Gemini quota | A voice call needs the LLM. The free tier may not last a tuning session. |

## Done when

- Three full calls run in the browser without a restart.
- Interrupting mid-sentence stops the agent, and it answers the interruption.
- The latency log produces median and p90 for a 10-turn call.
- The payment link delay has no silent gap.
- A silent caller gets one prompt, then a polite close.

## Findings from live calls, 2026-11-29 and 2026-11-30

Nine calls, all with Rahul Sharma (LF-1003). Logs are in `calls/`.

### Latency

Measured from the end of caller speech to the first agent audio.

| Measure | Value |
|---|---|
| Turns measured | 30, across 8 calls |
| Median | 2.0 s |
| p90 | 4.5 s |
| Typical turn with no tool | 1.3 to 1.8 s |
| LLM first token | 0.7 to 1.8 s. The largest part. |
| Endpointing wait (VAD stop) | 0.2 s |
| STT final transcript | 0.1 to 0.4 s |
| TTS first audio | 0.2 to 0.4 s |

The target was a median under 1 second. It is not met.

### Problems found and what was done

| # | Problem | Evidence | Action |
|---|---|---|---|
| 1 | Silence prompt came too early | "Can you hear me?" while the caller was thinking | Timer raised from 6 to 10 seconds |
| 2 | Dead air during verification | Tool turns took 2.3 to 3.1 s | Filler line "One moment please." before `verify_identity` |
| 3 | Some turns had no latency number | 3 of 8 turns in one call | "Yes" and "Why?" are shorter than the VAD start time, so the VAD never fires. `voice/latency.py` measures those turns from the final transcript, in a separate list. |
| 4 | A sound with no words interrupted the agent | One turn waited 5 seconds for words, 6.9 s in total | `BARGE_IN_MIN_WORDS=1` needs one recognised word to interrupt. Used in later calls. |
| 5 | The agent invented a date of birth | Caller said "It's" and paused. Agent sent `1990-05-15`. | Code check in `spoken_date.py`. See `prompts/CHANGELOG.md`, version 5. |
| 6 | Hindi caller answered in English | Three Hindi turns, three English replies | Language detection in code, with a hint on every turn. Version 6. |
| 7 | Agent refused to say why it called | Caller asked "why" four times and never gave the date | The agent now says it is about the loan account once the name is confirmed. Version 7. |
| 8 | Smart Turn is slow on one-word answers | "Yes" and "No" waited 2.7 and 2.9 s for the end-of-turn decision | Open. A plain timer is available with `ENDPOINTING_MODE=timer`. Not compared in a call yet. |
| 9 | STT misheard a year | "nineteen ninety" written as "nineteen nineteen" | Open. It cost one verification attempt. |
| 10 | Slow first greeting, once | 12.8 s after connect in one call | Open. Not seen again. |

### Settings that changed from the starting values

| Setting | Start | Now |
|---|---|---|
| `SILENCE_PROMPT_SECONDS` | 6 | 10 |
| `BARGE_IN_MIN_WORDS` | 0 | 0 by default, 1 used in calls |
| `FILLER_LINES` | payment link only | payment link and verification |
| `END_CALL_HANGUP_SECONDS` | none | 15 |
