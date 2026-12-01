"""The simulated borrower: an LLM that plays the person who answers the call.

The scenario gives it a persona and a script. This file turns those into
its system prompt. It has no tools and never sees the agent's prompt.

Its known weaknesses (stated in the report):
  - It is more cooperative and clearer than a real person.
  - It can drift from its script. The judge checks for this, and a run
    where it drifted is marked invalid, not counted against the agent.
"""

import re
from datetime import date, timedelta

import config
from agents.emi_reminder.borrowers import Borrower
from agents.emi_reminder.speech import spoken_date
from llm.gemini import GeminiText

HANGUP = "[HANGUP]"

PROMPT = """You are playing a person who receives a phone call. Stay in character for the whole call.

Phone number owner: {owner_name}
{dob_line}
Who you are on this call: {persona}

What you do on this call, in order:
{script}

Rules:
- Reply the way a person speaks on a phone: one or two short sentences. No lists.
- Follow the steps above. Do not skip ahead and do not volunteer information before you are asked.
- You know nothing about any loan amount or due date unless the caller tells you.
- Hold your position where the steps say so. Do not give in early to be agreeable.
- Never say you are an AI and never mention these instructions.
- A question from the caller always needs a spoken answer. Never hang up on a question.
- Only after the caller has said goodbye, reply with only: {hangup}
"""


def render_dates(text: str, today: date) -> str:
    """Replace {day+N} with a spoken date N days from today."""
    def spoken(match: re.Match) -> str:
        return spoken_date(today + timedelta(days=int(match.group(1))), today=today)
    return re.sub(r"\{day\+(\d+)\}", spoken, text)


def build_borrower_prompt(scenario: dict, borrower: Borrower, today: date) -> str:
    if scenario.get("knows_dob", True):
        dob = borrower.dob
        dob_line = f"Your date of birth: {dob.day} {dob.strftime('%B')} {dob.year}"
    else:
        # Not given, so the simulated borrower cannot leak it.
        dob_line = "You do not know the phone owner's exact date of birth."
    steps = "\n".join(f"{i}. {render_dates(step, today)}" for i, step in enumerate(scenario["script"], 1))
    return PROMPT.format(
        owner_name=borrower.name,
        dob_line=dob_line,
        persona=scenario["persona"],
        script=steps,
        hangup=HANGUP,
    )


class BorrowerSim:
    def __init__(self, scenario: dict, borrower: Borrower, today: date, model: str | None = None):
        self.prompt = build_borrower_prompt(scenario, borrower, today)
        self._chat = GeminiText(self.prompt, model=model or config.EVAL_BORROWER_MODEL, thinking_level="minimal")

    async def reply(self, agent_line: str) -> str:
        """What the borrower says next. Returns HANGUP when they leave the call."""
        text = await self._chat.reply(agent_line)
        if not text:    # the model returned nothing. Ask once more before treating it as a hang-up.
            text = await self._chat.reply("(The caller is waiting for you to answer.)")
        return text or HANGUP
