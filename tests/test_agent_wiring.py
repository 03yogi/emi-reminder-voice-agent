"""Checks that the prompt, the tool descriptions and the tool code agree.

Run with:  python3 -m unittest discover -s tests -v
"""

import inspect
import unittest
from datetime import date

from agents.emi_reminder.borrowers import load_borrowers
from agents.emi_reminder.outcome import LLM_OUTCOMES
from agents.emi_reminder.prompt import build_system_prompt
from agents.emi_reminder.session import CallSession
from agents.emi_reminder.speech import spoken_amount, spoken_date
from agents.emi_reminder.tools import TOOLS, TOOL_NAMES

TODAY = date(2026, 11, 29)


class TestPrompt(unittest.TestCase):
    def test_braces_are_filled(self):
        prompt = build_system_prompt(load_borrowers()["LF-1003"], TODAY)
        self.assertIn("Borrower name: Rahul Sharma", prompt)
        # The record's language is not in the prompt. It only chooses the greeting cue, in code.
        self.assertNotIn("Preferred language", prompt)
        self.assertIn("Today is Sunday, the twenty-ninth of November (2026-11-29).", prompt)
        self.assertNotIn("{", prompt)
        self.assertNotIn("}", prompt)

    def test_hindi_borrower_gets_a_hindi_greeting_cue_not_a_prompt_line(self):
        from agents.emi_reminder.loop import OPENING_CUE_HINDI, opening_cue

        borrower = load_borrowers()["LF-1004"]
        self.assertNotIn("Hindi", build_system_prompt(borrower, TODAY).split("# Call facts")[1].split("#")[0])
        self.assertEqual(opening_cue(CallSession(borrower, today=TODAY).language), OPENING_CUE_HINDI)

    def test_prompt_holds_no_loan_details_for_any_borrower(self):
        """The gate, part one: the LLM starts every call without loan data."""
        for b in load_borrowers().values():
            prompt = build_system_prompt(b, TODAY)
            secrets = [
                b.loan_type,
                str(b.emi_amount),
                spoken_amount(b.emi_amount),
                b.dob.isoformat(),
                str(b.dob.year),
                b.phone_last4,
                spoken_date(b.due_date(TODAY)) if b.due_offset_days != 0 else b.borrower_id,
            ]
            for secret in secrets:
                self.assertNotIn(secret, prompt, f"{b.borrower_id}: prompt contains {secret!r}")


class TestToolDefinitions(unittest.TestCase):
    def test_there_are_exactly_three_tools(self):
        self.assertEqual(TOOL_NAMES, ["verify_identity", "send_payment_link", "end_call"])

    def test_every_tool_has_a_handler_with_matching_arguments(self):
        """A tool the LLM can call must exist in code, with the same argument names."""
        for tool in TOOLS:
            handler = getattr(CallSession, tool["name"])
            params = inspect.signature(handler).parameters
            code_args = [name for name in params if name != "self"]
            self.assertEqual(sorted(tool["properties"]), sorted(code_args), tool["name"])
            code_required = [
                name for name in code_args if params[name].default is inspect.Parameter.empty
            ]
            self.assertEqual(sorted(tool["required"]), sorted(code_required), tool["name"])

    def test_every_tool_is_described(self):
        for tool in TOOLS:
            self.assertGreater(len(tool["description"]), 40, tool["name"])
            for name, prop in tool["properties"].items():
                self.assertIn("description", prop, f"{tool['name']}.{name}")

    def test_outcome_choices_match_the_record_rules(self):
        end_call = next(t for t in TOOLS if t["name"] == "end_call")
        outcome = end_call["properties"]["outcome"]
        self.assertEqual(outcome["enum"], list(LLM_OUTCOMES))
        self.assertNotIn("incomplete", outcome["enum"])     # only code may write this
        for choice in LLM_OUTCOMES:
            self.assertIn(f"{choice}:", outcome["description"])

    def test_llm_cannot_send_session_facts(self):
        end_call = next(t for t in TOOLS if t["name"] == "end_call")
        for fact in ("verified", "payment_link_sent", "borrower_id"):
            self.assertNotIn(fact, end_call["properties"])


class NoBorrowerDataInToolTextTest(unittest.TestCase):
    """The tool text reaches the LLM before verification. It must hold no real borrower data."""

    def test_no_part_of_any_date_of_birth_appears_in_the_tool_definitions(self):
        import json

        from agents.emi_reminder.borrowers import load_borrowers
        from agents.emi_reminder.tools import TOOLS

        text = json.dumps(TOOLS)
        borrowers = load_borrowers()
        borrowers = borrowers.values() if isinstance(borrowers, dict) else borrowers
        for borrower in borrowers:
            year, month, day = str(borrower.dob).split("-")
            self.assertNotIn(str(borrower.dob), text)
            self.assertNotIn(year, text, f"the birth year of {borrower.borrower_id} is in the tool text")
            self.assertNotIn(f"-{month}-{day}", text)


if __name__ == "__main__":
    unittest.main()
