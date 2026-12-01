"""Gemini clients for text mode (terminal chat and evals).

This is the only file that knows about the Gemini SDK.

    GeminiLLM    drives the agent. It has tools. The turn loop in
                 agents/emi_reminder/loop.py talks to it through three
                 methods: add_user, add_tool_results, generate.
    GeminiText   a plain chat with no tools. The evals use it for the
                 simulated borrower and for the judge.

Each client keeps its own message list and sends all of it on every call,
because the LLM itself has no memory.

In a voice call this file is not used. Pipecat has its own Gemini connector.
"""

import asyncio
import os
import re

from google import genai
from google.genai import errors, types

import config
from agents.emi_reminder.loop import LLMReply, ToolCall

# Counts every wait caused by the free-tier rate limit, across all clients.
# The eval report shows it, because waiting distorts the reply times.
rate_limit_waits = 0


def _client(api_key: str | None) -> genai.Client:
    api_key = api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set. Copy .env.example to .env and add your key.")
    return genai.Client(api_key=api_key)


async def _request(owner, client: genai.Client, model: str, contents: list, cfg: types.GenerateContentConfig):
    """One call to Gemini. On a rate limit (429), wait as long as Gemini asks, then retry.

    The time spent waiting is added to owner.waited_seconds, so reply times
    can be reported without it. A paying account would not have these waits.
    """
    global rate_limit_waits
    for wait_number in range(config.LLM_RATE_LIMIT_WAITS + 1):
        try:
            return await client.aio.models.generate_content(model=model, contents=contents, config=cfg)
        except errors.ClientError as e:
            if e.code != 429 or wait_number == config.LLM_RATE_LIMIT_WAITS:
                raise
            asked = re.search(r"retry in ([\d.]+)s", str(e))
            seconds = float(asked.group(1)) + 1 if asked else 15
            seconds = min(seconds, config.LLM_RATE_LIMIT_MAX_WAIT)
            rate_limit_waits += 1
            owner.waited_seconds += seconds
            await asyncio.sleep(seconds)


def _add_user_parts(contents: list, parts: list[types.Part]) -> None:
    # Gemini expects turns to alternate user / model. If the last entry is
    # already from the user side, extend it instead of adding another.
    if contents and contents[-1].role == "user":
        contents[-1].parts.extend(parts)
    else:
        contents.append(types.Content(role="user", parts=parts))


class GeminiLLM:
    """The agent's LLM, with tools."""

    def __init__(self, system_prompt: str, tools: list[dict], *, model: str | None = None, api_key: str | None = None):
        self._client = _client(api_key)
        self._model = model or config.LLM_MODEL
        self._config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=[types.Tool(function_declarations=[self._declare(tool) for tool in tools])],
            # We run tools ourselves, through CallSession. The SDK must not run anything.
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
            # Less thinking means a faster first token. That matters on a phone call.
            thinking_config=types.ThinkingConfig(thinking_level=config.LLM_THINKING_LEVEL),
        )
        self._contents: list[types.Content] = []   # the message list
        self.waited_seconds = 0.0                  # time lost to the free-tier rate limit

    @staticmethod
    def _declare(tool: dict) -> types.FunctionDeclaration:
        """Convert our neutral tool shape to Gemini's."""
        return types.FunctionDeclaration(
            name=tool["name"],
            description=tool["description"],
            parameters_json_schema={
                "type": "object",
                "properties": tool["properties"],
                "required": tool["required"],
            },
        )

    def add_user(self, text: str) -> None:
        _add_user_parts(self._contents, [types.Part(text=text)])

    def add_tool_results(self, results: list[tuple[ToolCall, dict]]) -> None:
        _add_user_parts(self._contents, [
            types.Part(function_response=types.FunctionResponse(id=call.id, name=call.name, response=result))
            for call, result in results
        ])

    async def generate(self) -> LLMReply:
        response = await _request(self, self._client, self._model, self._contents, self._config)
        content = response.candidates[0].content if response.candidates else None
        if content is None or not content.parts:
            return LLMReply()

        # Keep the model's reply exactly as received. It can carry hidden
        # "thought signatures" that Gemini requires back on the next call.
        self._contents.append(content)

        reply = LLMReply()
        for part in content.parts:
            if part.function_call:
                call = part.function_call
                reply.tool_calls.append(ToolCall(name=call.name, args=dict(call.args or {}), id=call.id))
            elif part.text and not part.thought:
                reply.text += part.text
        return reply


class GeminiText:
    """A plain chat with no tools. Used by the evals: the simulated borrower and the judge."""

    def __init__(
        self,
        system_prompt: str,
        *,
        model: str,
        json_output: bool = False,
        thinking_level: str | None = None,
        api_key: str | None = None,
    ):
        self._client = _client(api_key)
        self._model = model
        self._config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            response_mime_type="application/json" if json_output else None,
            thinking_config=types.ThinkingConfig(thinking_level=thinking_level) if thinking_level else None,
        )
        self._contents: list[types.Content] = []
        self.waited_seconds = 0.0

    async def reply(self, text: str) -> str:
        _add_user_parts(self._contents, [types.Part(text=text)])
        response = await _request(self, self._client, self._model, self._contents, self._config)
        content = response.candidates[0].content if response.candidates else None
        if content is None or not content.parts:
            return ""
        self._contents.append(content)
        return "".join(p.text for p in content.parts if p.text and not p.thought).strip()
