"""Builds the system prompt for one call.

The prompt text lives in prompts/emi_reminder_system_prompt.md, so it can
be read and edited without touching code. This file fills in the {braces}.

Only three facts about the borrower go in: the name, the preferred
language, and today's date. Nothing about the loan. Loan details reach the
LLM later, through the verify_identity tool result.
"""

from datetime import date

import config

from .borrowers import Borrower
from .speech import spoken_date

LANGUAGE_NAMES = {"en": "English", "hi": "Hindi"}


# Added for voice calls only. Text-to-speech voices read Hindi best in its
# own script. In text mode we leave Hindi in Roman letters, which is easier
# to read in a terminal.
DEVANAGARI_NOTE = """
# Script
You are heard, not read. Write Hindi words in Devanagari script and English
words in Latin script, in the same sentence. Example:
"आपका EMI twelve thousand five hundred rupees है, और यह four December को due है।"
"""


def build_system_prompt(borrower: Borrower, today: date | None = None, *, hindi_script: str = "roman") -> str:
    today = today or date.today()
    template = config.PROMPT_FILE.read_text(encoding="utf-8")
    if hindi_script == "devanagari":
        template += DEVANAGARI_NOTE
    return template.format(
        name=borrower.name,
        language=LANGUAGE_NAMES.get(borrower.preferred_language, "English"),
        weekday=today.strftime("%A"),
        today_spoken=spoken_date(today),
        today_iso=today.isoformat(),
    )
