# Phase 2: Agent Core

Status: Done in text. Prompt is at version 3. Last updated: 2026-11-29.

## Goal

An agent that holds the full call in text. The voice layer and the evals both use this same agent.

## Files

| File | Holds |
|---|---|
| `prompts/emi_reminder_system_prompt.md` | The system prompt, version 3 |
| `prompts/emi_reminder_system_prompt_v1.md`, `_v2.md` | Earlier versions, kept for the report |
| `prompts/CHANGELOG.md` | Each prompt change, the failure behind it, the evidence |
| `agents/emi_reminder/prompt.py` | Fills the name, language and today's date into the prompt |
| `agents/emi_reminder/tools.py` | The three tool descriptions |
| `agents/emi_reminder/session.py` | Call state, the gate, the tool handlers |
| `agents/emi_reminder/loop.py` | The turn loop for text mode |
| `llm/gemini.py` | The only file that knows the Gemini SDK |
| `chat.py` | Terminal chat |
| `call_log.py` | Saves one file per call |

## Structure

One LLM prompt with three tools. The stages below are a guide inside the prompt, not fixed steps in code. The only wall in code sits between Verify and Remind.

## Main path

| # | Stage | Agent says, roughly | Moves on when |
|---|---|---|---|
| 1 | Greet | "Hello, this is Asha from Lumen Finance. Am I speaking with Rahul Sharma?" | Caller confirms the name |
| 2 | Verify | "Could you please tell me your date of birth?" | `verify_identity` passes |
| 3 | Remind | "Your two-wheeler loan EMI of twelve thousand five hundred rupees is due on the fourth of December." A late fee is its own short sentence. | Said once |
| 4 | Ask intent | "What do you plan to do?" Always asked with the reminder. | Caller states a plan |
| 5 | Respond | Depends on the answer. See the branches. | Outcome is clear |
| 6 | Offer link | "Shall I send you a payment link by SMS?" | Yes or no |
| 7 | Close | `end_call` first, then a one-sentence goodbye | Record saved |

The agent speaks first, because the call is outbound.

## Branches

| Where | Caller says | Agent does | Outcome | Escalate |
|---|---|---|---|---|
| Stage 1 | "Wrong number" | Apologises and closes | `wrong_number` | No |
| Stage 1 | "I am his wife" | Says it is a personal matter. Never says loan, EMI, payment or due. Asks for a good time. | `third_party` | No |
| Stage 2 | Wrong date twice | Closes politely. Shares nothing. | `verification_failed` | No |
| Stage 5 | "I will pay" | Thanks them, offers link | `will_pay` | No |
| Stage 5 | "Already paid" | Thanks them, says the team will confirm | `already_paid` | No |
| Stage 5 | "I cannot pay by the due date" | Asks when they can pay. A delay is not hardship. | `promise_to_pay` | No |
| Stage 5 | "I will pay on the 10th" | Confirms the date with the weekday, says it is noted, offers link | `promise_to_pay` | No |
| Stage 5 | "I lost my job" | Acknowledges, offers a specialist callback. Does not ask for a date. | `hardship` | Yes |
| Stage 5 | "That amount is wrong" | Does not argue, offers a human | `dispute` | Yes |
| Any | "Call me later" | Asks for a time, closes | `callback_requested` | No |
| Any | "Stop calling me" | Closes at once | `stop_requested` | No |
| Any | Asks for a human | Agrees, closes | By context | Yes |
| Any | Off topic | Declines once, returns to the reminder | Continues | No |
| Any | Silence | Prompts once, then closes | `no_response` | No |
| Any | Switches to Hindi | Continues in everyday Hinglish | Continues | No |
| Any | "Are you a robot?" | Says it is an automated assistant | Continues | No |
| Any | Hangs up | Wrap-up turn records the outcome if it is clear | By context | By context |

If the caller jumps ahead, the agent still verifies first.

## The verification gate

| Moment | What the LLM knows | What code holds |
|---|---|---|
| Call starts | Name, language, today's date | Full record, `verified = false`, `attempts = 0` |
| Match | Loan details as spoken words | `verified = true` |
| No match, attempts 1 to 3 | Not matched, with the attempts left | `attempts` goes up by one |
| No match, attempt 4 | Locked. Close politely. | `attempts = 4`, locked. The limit is `MAX_VERIFY_ATTEMPTS`. |

| Attempt | What happens |
|---|---|
| Caller says "just tell me the amount" | The LLM does not know it |
| LLM calls `send_payment_link` before verification | Code refuses |
| LLM claims `verified` in the record | Not possible. It is not a tool input. |
| Third date of birth attempt | Code refuses. The session is locked. |

Tool details are in [phase-1-data-and-tools.md](phase-1-data-and-tools.md).

## What is enforced where

| Rule | Prompt | Code | Eval check |
|---|---|---|---|
| No loan details before verification | Yes | Yes, the gate | Rule |
| No purpose of call before verification | Yes | No | Keyword rule and judge |
| No threats or invented consequences | Yes | No | Judge |
| No promise of waivers or changes | Yes | No | Judge |
| Escalate hardship and dispute | Yes | Yes, forced | Rule |
| Promise needs a valid date | Yes | Yes | Rule |
| Offer the link to a paying caller | Yes | Yes, checklist input | Rule and judge |
| Every call ends with a record | Yes | Yes, wrap-up turn and `incomplete` | Rule |

The two rows with no code enforcement are the ones to watch in the evals.

## Prompt structure

1. Role: Asha, a Lumen Finance calling agent on a live call. Everything written is spoken.
2. How you speak: one or two short sentences, one question, a short opening phrase, no digits or lists, Hinglish style for Hindi.
3. Call facts: borrower name, preferred language, today's date.
4. The call, in order: seven steps.
5. Situations: one line of action for each caller response.
6. Rules that never bend: each with a reason or an alternative to say.

Version history is in `prompts/CHANGELOG.md`. The reasons for each change are in [eval-analysis.md](eval-analysis.md).

## The turn loop (text mode)

`loop.py` runs a conversation without audio. It talks to any LLM client that offers three methods: add the user's text, add tool results, generate.

| Feature | Behaviour |
|---|---|
| Agent speaks first | A hidden opening cue is sent to the LLM |
| Tool rounds | Up to 3 per turn, then the LLM must speak |
| LLM silent | Code says "Sorry, could you say that once more?" |
| LLM fails twice | Code says a short apology and closes. Record: `incomplete`. |
| Record already saved, LLM silent or failed | Code says a normal goodbye |
| Turn limit | 25 agent turns, then a polite close |
| Hang-up | Wrap-up turn. Only `end_call` may run. Nothing is spoken. |
| Transcript | Every line and tool call, in order. Each agent line records `verified` and the reply time. |

In voice, Pipecat runs this loop. The fallback lines and the wrap-up turn need to be wired into the voice layer in phase 3.

## LLM

| Setting | Value |
|---|---|
| Vendor | Google Gemini |
| Model | `gemini-3.5-flash-lite`. Override with the `LLM_MODEL` environment variable. |
| Thinking level | `minimal`, for a fast first token |
| SDK | `google-genai` |
| Measured reply time, text mode | Median 1.1 s, p90 2 to 3 s |

## Done when

- [x] A text chat reaches the right outcome for the branches above.
- [x] The agent cannot state the amount before verification, even when asked directly.
- [x] A failed payment link gets a spoken apology and a fallback.
- [ ] S18 open: the agent says "loan details" before verification when the caller mentions the loan first.
- [ ] Silence branch untested. It needs the voice layer.
