# High-Level Design

Last updated: 2026-11-29. The voice layer in this picture is designed but not built.

## The system in one picture

```
                        YOUR LAPTOP
┌────────────────────────────────────────────────────────────┐
│  Browser page (Pipecat's built-in client)                  │
│  [Connect]   mic / speaker                                 │
│        │  WebRTC audio                                     │
│        ▼                                                   │
│  ┌──────────────── VOICE LAYER (Pipecat) ───────────────┐  │
│  │ Transport → VAD → STT → LLM → TTS → Transport        │  │
│  └───────────────────│──────│──────│─────────────────── ┘  │
│                      │      │      │                       │
│  ┌───────────────────┼──────┼──────┼────────────────────┐  │
│  │ CONVERSATIONAL AGENT (plain Python, no Pipecat)      │  │
│  │   prompt   tools   session state   outcome rules     │  │
│  └───────────┬──────────────────────────┬───────────────┘  │
│              ▼                          ▼                  │
│      data/borrowers.json     outcomes/outcomes.jsonl       │
│                              calls/<call_id>.json          │
│                                                            │
│  TEXT MODE: chat.py and evals/run.py                       │
│  use the same agent through loop.py and llm/gemini.py      │
└──────────────────────│──────│──────│───────────────────────┘
                       ▼      ▼      ▼
                  STT vendor  Gemini  TTS vendor   (internet)
```

## The parts

| Part | Job | Runs on | Built |
|---|---|---|---|
| Browser page | Carries audio, starts the call | Laptop | Comes with Pipecat |
| Voice layer | Audio in and out, turn-taking, streaming | Laptop | No |
| VAD | Detects speech | Laptop | Comes with Pipecat |
| STT, LLM, TTS models | Hear, think, speak | Vendor cloud | LLM chosen. STT and TTS open. |
| Conversational agent | Prompt, tools, gate, record rules | Laptop | Yes |
| Turn loop for text mode | Runs a conversation with no audio | Laptop | Yes |
| Terminal chat | You type as the borrower | Laptop | Yes |
| Eval runner | An LLM plays the borrower, then scoring | Laptop | Yes |
| Borrower data | Eight mock borrowers | File | Yes |
| Outcome log and call logs | One record and one full log per call | Files | Yes |

There is no database, no server to deploy, and no queue. The assignment does not want them.

## One normal turn (voice)

| # | What happens | Where |
|---|---|---|
| 1 | Borrower speaks | Browser |
| 2 | Audio reaches the pipeline | Transport |
| 3 | VAD and endpointing decide the turn is over | Voice layer |
| 4 | Audio becomes text | STT vendor |
| 5 | Text is added to the message list | Voice layer |
| 6 | Prompt, list and tools go to the LLM | LLM vendor |
| 7 | Reply streams back, sentence by sentence | Voice layer |
| 8 | Each sentence becomes audio | TTS vendor |
| 9 | Borrower hears Asha | Browser |

## One tool turn

Steps 1 to 6 are the same. Then:

| # | What happens | Where |
|---|---|---|
| 7 | The LLM returns a tool request, not speech | LLM vendor |
| 8 | The session runs the tool and checks the gate | Agent, on the laptop |
| 9 | The result is added to the message list | Loop or voice layer |
| 10 | The LLM is called again and now speaks | LLM vendor |
| 11 | Speech goes through TTS to the borrower | TTS vendor, browser |

A tool turn calls the LLM twice. That is why it is slower and needs a filler line in voice.

## The turn loop

```
1. Add the borrower's text to the message list
2. Send prompt + message list + tools to the LLM
3. Look at what came back:
      ├── speech     → give it to the borrower. Turn is over.
      └── tool call  → run it in the session
                       add the result to the message list
                       go back to step 2
4. If the session says "ended", stop the call
```

| Mode | Who runs the loop |
|---|---|
| Voice call | Pipecat. It has this loop built in. |
| Text chat and evals | `agents/emi_reminder/loop.py` |

## Where each kind of state lives

| State | Lives in | Why |
|---|---|---|
| The conversation | Message list. In text mode, inside `llm/gemini.py`. In voice, inside Pipecat. | The LLM needs it every turn |
| Verified, attempts, locked, link sent, link attempted, ended | `CallSession` object | Hard facts must not depend on the LLM |
| Borrower record, including date of birth | `CallSession`. Released only through the gate. | Privacy |
| Outcome record | `outcomes/outcomes.jsonl` | The required result |
| Transcript, tool calls, reply times | `calls/<call_id>.json` | Debugging, demo, evals |

Each call gets a fresh session. Nothing carries over between calls.

## The gate

The LLM starts every call with three facts: the name, the language and today's date. `_loan_details()` in `session.py` is the only place loan details leave the session, and it runs only after the date of birth matches. Tests check that the prompt holds no loan detail for any of the eight borrowers.

## Rules that code enforces, beyond the gate

Added after eval and live-call failures. Each one began as a prompt line that the model did not hold.

| Rule | Where | How |
|---|---|---|
| The date of birth must be the caller's own | `spoken_date.py`, called by `verify_identity` | The session keeps the caller's words from before verification. Code reads them as numbers and checks the day, month and year of the date the LLM sent. |
| Follow the caller's language | `language.py`, called from `loop.py` and `voice/call.py` | Devanagari letters or common Roman Hindi words mean Hindi. Every caller turn and tool result carries a one-line language instruction. |
| Offer a payment link | `end_call` | A paying outcome is rejected until the link was offered or tried. |
| Hardship and disputes escalate | `outcome.py` | Forced, whatever the LLM sends. |

## The two ways to run the agent

| | Voice call | Text mode |
|---|---|---|
| Who is the borrower | A person on the mic | You typing, or an LLM in the evals |
| Voice layer | Used | Not used |
| LLM connection | Pipecat's Gemini connector | `llm/gemini.py` with the `google-genai` SDK |
| Agent: prompt, tools, session, rules | Same | Same |

## Safety limits

| Risk | Limit |
|---|---|
| LLM keeps calling tools and never speaks | 3 tool rounds per turn, then a fallback line |
| LLM calls a tool that does not exist, or with bad arguments | The session returns an error result. The call continues. |
| LLM vendor fails | One retry, then a polite close and an `incomplete` record |
| Vendor rate limit | Text mode waits and retries. The wait is not counted as reply time. |
| Call never ends | 25 agent turns, then a polite close |
| Caller hangs up before a record | Wrap-up turn, then `incomplete` if nothing is clear |

## What would change for production telephony

Only the transport. A SIP or telephony provider replaces the browser. The agent, tools and evals stay the same. Two things get harder: 8 kHz phone audio lowers STT accuracy, and calls can reach voicemail.
