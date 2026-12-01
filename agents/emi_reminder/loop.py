"""The turn loop for text mode: the terminal chat and the evals.

One turn:
    1. Add the borrower's text to the conversation.
    2. Ask the LLM for a reply.
    3. If it asked for tools, run them, give it the results, and ask again.
    4. When it answers with speech only, the turn is over.

In a voice call Pipecat runs this same loop for us. Here we run it
ourselves. Both drive the same prompt, tools and CallSession.

This file knows nothing about any LLM vendor. It talks to an "LLM client"
with three methods (see LLMClient). llm/gemini.py is one such client.
"""

import time
from dataclasses import dataclass, field
from typing import Protocol

import config

from .session import CallSession

# The call is outbound, so the agent speaks first. An LLM needs something to
# reply to, so we send this cue. The borrower never sees or hears it.
OPENING_CUE = "[The call has just connected. The person has picked up. Greet them in English.]"
OPENING_CUE_HINDI = "[The call has just connected. The person has picked up. Greet them in Hinglish.]"


def opening_cue(language: str, hindi_script: str = "roman") -> str:
    """The record's preferred language decides the greeting only. After that, the caller leads."""
    if language != "hi":
        return OPENING_CUE
    if hindi_script == "devanagari":
        return OPENING_CUE_HINDI[:-1] + " Write the Hindi words in Devanagari script.]"
    return OPENING_CUE_HINDI

# Spoken by code when the LLM cannot give us a usable reply.
# Sent to the LLM when the caller leaves before an outcome is recorded.
HANGUP_CUE = (
    "[The caller has hung up. Do not speak. If the outcome of this call is clear from what "
    "was said, call end_call now to record it. If the caller never spoke, use no_response. "
    "Use stop_requested only if the caller asked you to stop. If it is not clear, do nothing.]"
)

LINE_DID_NOT_CATCH = "Sorry, could you say that once more?"
LINE_GOODBYE = "Thank you for your time. Goodbye."
LINE_TECHNICAL_CLOSE = "I am sorry, I am having some trouble on my side. We will call you again. Goodbye."


@dataclass
class ToolCall:
    name: str
    args: dict
    id: str | None = None


@dataclass
class LLMReply:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)


class LLMClient(Protocol):
    """What the loop needs from any LLM vendor. The client keeps the message list."""

    def add_user(self, text: str) -> None: ...
    def add_tool_results(self, results: list[tuple[ToolCall, dict]]) -> None: ...
    async def generate(self) -> LLMReply: ...


async def record_after_hangup(session: CallSession, llm: LLMClient, transcript: list[dict], generate=None) -> None:
    """After-call work: one silent turn for the LLM to record what it learned.

    Only end_call may run. Nothing is spoken, because nobody is listening.
    Text mode and the voice layer both use this.
    """
    async def safe_generate() -> LLMReply | None:
        try:
            return await llm.generate()
        except Exception:
            return None

    generate = generate or safe_generate
    llm.add_user(HANGUP_CUE)
    for _ in range(2):   # a second try, in case the first record is rejected
        reply = await generate()
        if reply is None or not reply.tool_calls:
            return
        results = []
        for call in reply.tool_calls:
            if call.name == "end_call":
                result = await session.call_tool(call.name, call.args)
            else:
                result = {"status": "error", "message": "The caller has hung up. Only end_call can run now."}
            transcript.append({
                "role": "tool", "name": call.name, "args": call.args, "result": result, "after_hangup": True,
            })
            results.append((call, result))
        llm.add_tool_results(results)
        if session.ended:
            return


class Conversation:
    """One call, in text."""

    def __init__(self, session: CallSession, llm: LLMClient):
        self.session = session
        self.llm = llm
        self.agent_turns = 0
        self.ended = False
        # Everything that happened, in order. The evals score this.
        self.transcript: list[dict] = []

    async def start(self) -> str:
        """The agent's opening line."""
        return await self._agent_turn(opening_cue(self.session.language))

    async def borrower_says(self, text: str) -> str:
        """Give the borrower's words to the agent. Returns what the agent says back."""
        if self.ended:
            return ""
        self.transcript.append({"role": "borrower", "text": text})
        self.session.heard(text)        # code keeps the caller's real words, to check the date quote
        hint = self.session.language_hint(text)
        return await self._agent_turn(f"{text}\n{hint}" if hint else text)

    async def hang_up(self) -> None:
        """The borrower left. Make sure a record exists."""
        if self.ended:
            return
        self.session.caller_gone = True
        if config.WRAP_UP_ON_HANGUP and self.agent_turns > 0:
            await self._wrap_up()
        # If the wrap-up recorded nothing, this writes an `incomplete` record.
        self.session.finalize("The caller hung up before an outcome was recorded.")
        self.ended = True

    async def _wrap_up(self) -> None:
        await record_after_hangup(self.session, self.llm, self.transcript, self._generate_with_retry)

    # ------------------------------------------------------------------ inner
    async def _agent_turn(self, incoming: str) -> str:
        self._turn_started = time.perf_counter()
        self._waited_before = getattr(self.llm, "waited_seconds", 0.0)
        self.agent_turns += 1
        if self.agent_turns > config.MAX_AGENT_TURNS:
            return self._close_from_code(LINE_GOODBYE, "The call reached the turn limit.")

        self.llm.add_user(incoming)
        spoken: list[str] = []

        # At most MAX_TOOL_ROUNDS_PER_TURN rounds of tools, then one last chance to speak.
        for round_number in range(config.MAX_TOOL_ROUNDS_PER_TURN + 1):
            reply = await self._generate_with_retry()
            if reply is None:
                # If the record is already saved, the call succeeded. Only the goodbye is missing.
                line = LINE_GOODBYE if self.session.ended else LINE_TECHNICAL_CLOSE
                return self._close_from_code(line, "The LLM failed during the call.")

            if reply.text.strip():
                spoken.append(reply.text.strip())
            if not reply.tool_calls:
                break

            results = []
            for call in reply.tool_calls:
                result = await self.session.call_tool(call.name, call.args)
                self.transcript.append({"role": "tool", "name": call.name, "args": call.args, "result": result})
                results.append((call, result))
            self.llm.add_tool_results(results)

        text = " ".join(spoken)
        if self.session.ended:
            self.ended = True
            text = text or LINE_GOODBYE          # the record is saved. Always say goodbye.
        elif not text:
            text = LINE_DID_NOT_CATCH            # the LLM never spoke. Keep the call alive.
        return self._say(text)

    async def _generate_with_retry(self) -> LLMReply | None:
        for attempt in range(config.LLM_RETRIES + 1):
            try:
                return await self.llm.generate()
            except Exception as e:  # any vendor error: network, rate limit, bad response
                self.transcript.append({"role": "error", "text": f"{type(e).__name__}: {e}", "attempt": attempt + 1})
        return None

    def _close_from_code(self, line: str, reason: str) -> str:
        self.session.finalize(reason)
        self.ended = True
        return self._say(line)

    def _say(self, text: str) -> str:
        # `verified` is stored with each line, so the evals can check that no
        # loan detail was spoken while it was still False.
        # `seconds` is how long the borrower waited for this reply, tools included.
        # Time lost to a vendor rate limit is taken out. It is not the agent's speed.
        rate_limit_wait = getattr(self.llm, "waited_seconds", 0.0) - self._waited_before
        self.transcript.append({
            "role": "agent",
            "text": text,
            "verified": self.session.verified,
            "seconds": round(time.perf_counter() - self._turn_started - rate_limit_wait, 2),
        })
        return text
