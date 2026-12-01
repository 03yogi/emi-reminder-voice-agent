"""Language detection and the per-turn hint."""

import unittest
from datetime import date

from agents.emi_reminder.borrowers import get_borrower
from agents.emi_reminder.language import HINTS, detect_language
from agents.emi_reminder.loop import OPENING_CUE, OPENING_CUE_HINDI, opening_cue
from agents.emi_reminder.session import CallSession


class TestDetectLanguage(unittest.TestCase):
    def test_devanagari_is_hindi(self):
        for text in ["क्यों चाहिए?", "मुझे समय नहीं रहा", "हाँ", "नहीं दे सकता."]:
            self.assertEqual(detect_language(text), "hi", text)

    def test_roman_hindi_is_hindi(self):
        for text in ["kyun chahiye?", "mujhe samay nahi hai", "haan ji", "main kal payment kar dunga"]:
            self.assertEqual(detect_language(text), "hi", text)

    def test_english_is_english(self):
        for text in ["Why do you need it?", "I will pay tomorrow.", "It is the fifth of March", "Maybe fourth of December."]:
            self.assertEqual(detect_language(text), "en", text)

    def test_one_short_word_gives_no_decision(self):
        for text in ["Yes.", "Ok", "No", "", "Hello?", "Not now."]:
            self.assertIsNone(detect_language(text), text)

    def test_a_bare_date_gives_no_decision(self):
        """A Hindi speaker also says a date in English numbers. Seen in a live call on 2026-12-01."""
        for text in ["Fifth March nineteen ninety", "March nineteen ninety.", "five March 1990", "5th March"]:
            self.assertIsNone(detect_language(text), text)

    def test_hinglish_with_english_nouns_is_hindi(self):
        self.assertEqual(detect_language("haan EMI ka payment kal kar dunga"), "hi")


class TestLanguageHint(unittest.TestCase):
    def session(self, borrower_id="LF-1003"):      # LF-1003: English on record. LF-1002: Hindi.
        return CallSession(get_borrower(borrower_id), today=date(2026, 11, 30))

    def test_every_turn_carries_the_current_language(self):
        s = self.session()
        self.assertEqual(s.language_hint("Why do you need it?"), HINTS["en"])
        self.assertEqual(s.language_hint("Yes."), HINTS["en"])
        self.assertEqual((s.language, s.language_switches), ("en", 0))

    def test_switch_to_hindi_and_stay_there(self):
        s = self.session()
        self.assertEqual(s.language_hint("क्यों चाहिए?"), HINTS["hi"])
        self.assertEqual(s.language_hint("मुझे समय नहीं रहा"), HINTS["hi"])
        self.assertEqual((s.language, s.language_switches), ("hi", 1))

    def test_a_short_yes_does_not_flip_a_hindi_caller_to_english(self):
        s = self.session()
        s.language_hint("क्यों चाहिए?")
        self.assertEqual(s.language_hint("Yes."), HINTS["hi"])
        self.assertEqual(s.language, "hi")

    def test_return_to_english(self):
        s = self.session()
        s.language_hint("क्यों चाहिए?")
        self.assertEqual(s.language_hint("Okay, tell me in English please."), HINTS["en"])
        self.assertEqual(s.language_switches, 2)

    def test_voice_calls_ask_for_devanagari(self):
        from agents.emi_reminder.language import HINT_HINDI_DEVANAGARI

        s = CallSession(get_borrower("LF-1003"), today=date(2026, 11, 30), hindi_script="devanagari")
        self.assertEqual(s.language_hint("Yes."), HINTS["en"])
        self.assertEqual(s.language_hint("क्यों चाहिए?"), HINT_HINDI_DEVANAGARI)
        self.assertIn("English", opening_cue("en", "devanagari"))
        self.assertIn("Devanagari", opening_cue("hi", "devanagari"))

    def test_hindi_date_of_birth_keeps_the_caller_in_hindi(self):
        s = self.session()
        s.language_hint("date of birth kyun chahiye?")
        self.assertEqual(s.language_hint("Paanch March unnees sau nabbe."), HINTS["hi"])
        self.assertEqual(s.language, "hi")

    def test_tool_results_carry_the_language(self):
        import asyncio

        s = self.session()
        english = asyncio.run(s.call_tool("verify_identity", {"date_of_birth": "x"}))
        self.assertEqual(english["language"], HINTS["en"])
        s.language_hint("kyun chahiye?")
        hindi = asyncio.run(s.call_tool("verify_identity", {"date_of_birth": "x"}))
        self.assertEqual(hindi["language"], HINTS["hi"])

    def test_hindi_record_starts_in_hindi(self):
        s = self.session("LF-1002")
        self.assertEqual(s.language, "hi")
        self.assertEqual(opening_cue(s.language), OPENING_CUE_HINDI)
        self.assertEqual(opening_cue("en"), OPENING_CUE)


if __name__ == "__main__":
    unittest.main()
