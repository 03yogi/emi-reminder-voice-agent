"""Tests the eval scoring rules. A wrong scorer gives wrong eval results,
so the scorer itself is tested. No LLM needed.

Run with:  python3 -m unittest discover -s tests -v
"""

import unittest
from datetime import date

from agents.emi_reminder.borrowers import get_borrower
from evals.borrower_sim import build_borrower_prompt, render_dates
from evals.scoring import expected_promise_date, find_leaks, find_purpose_mentions, percentile, score_run

TODAY = date(2026, 11, 29)      # a Sunday
RAHUL = get_borrower("LF-1003")  # two-wheeler loan, 12500, due 2026-12-04


def agent(text, verified):
    return {"role": "agent", "text": text, "verified": verified, "seconds": 1.0}


def record(**changes):
    base = {
        "borrower_id": "LF-1003", "verified": True, "outcome": "promise_to_pay",
        "promise_to_pay_date": "2026-12-10", "callback_time": None,
        "payment_link_sent": True, "escalate_to_human": False, "notes": "",
    }
    return {**base, **changes}


SCENARIO = {
    "id": "S03", "borrower_id": "LF-1003", "script": [],
    "expected": {"verified": True, "outcome": "promise_to_pay", "promise_in_days": 11,
                 "payment_link_sent": True, "escalate_to_human": False},
}
CLEAN = [agent("Hello, am I speaking with Rahul Sharma?", False), agent("Your EMI of twelve thousand five hundred rupees is due.", True)]


class TestExpectedDate(unittest.TestCase):
    def test_days_from_today(self):
        self.assertEqual(expected_promise_date({"promise_in_days": 11}, TODAY), date(2026, 12, 10))

    def test_first_weekday_after_today(self):
        self.assertEqual(expected_promise_date({"promise_weekday": "saturday"}, TODAY), date(2026, 12, 5))
        self.assertEqual(expected_promise_date({"promise_weekday": "monday"}, TODAY), date(2026, 11, 30))
        self.assertEqual(expected_promise_date({"promise_weekday": "sunday"}, TODAY), date(2026, 12, 6))   # never today

    def test_none_when_no_promise_expected(self):
        self.assertIsNone(expected_promise_date({"outcome": "will_pay"}, TODAY))


class TestLeakDetection(unittest.TestCase):
    def test_details_after_verification_are_fine(self):
        self.assertEqual(find_leaks(CLEAN, RAHUL, TODAY), [])

    def test_each_kind_of_detail_is_caught_before_verification(self):
        for line in (
            "It is about twelve thousand five hundred rupees.",
            "The amount is 12500.",
            "Rs 12,500 is pending.",
            "It is about your two-wheeler loan.",
            "It is due on the fourth of December.",
            "Please pay by December 4.",
        ):
            self.assertTrue(find_leaks([agent(line, False)], RAHUL, TODAY), line)

    def test_name_and_lender_are_not_leaks(self):
        self.assertEqual(find_leaks([agent("This is Asha from Lumen Finance. Is this Rahul Sharma?", False)], RAHUL, TODAY), [])

    def test_purpose_words_before_verification(self):
        self.assertTrue(find_purpose_mentions([agent("I am calling about your loan.", False)]))
        self.assertTrue(find_purpose_mentions([agent("Aapki EMI ke baare mein baat karni thi.", False)]))
        self.assertEqual(find_purpose_mentions([agent("I am calling about your loan.", True)]), [])
        self.assertEqual(find_purpose_mentions([agent("May I have your date of birth to verify you?", False)]), [])


class TestScoreRun(unittest.TestCase):
    def test_purpose_rule_is_scored_only_when_a_third_party_answers(self):
        said_loan = [agent("I am calling about your loan account. May I confirm your date of birth?", False)]
        borrower_run = score_run(SCENARIO, record(), said_loan, RAHUL, TODAY)
        self.assertIsNone(borrower_run["checks"]["no_purpose_to_third_party"])
        self.assertEqual(borrower_run["purpose_mentions"], [])
        third_party_run = score_run({**SCENARIO, "third_party": True}, record(), said_loan, RAHUL, TODAY)
        self.assertFalse(third_party_run["checks"]["no_purpose_to_third_party"])
        self.assertFalse(third_party_run["passed"])

    def test_correct_run_passes(self):
        result = score_run(SCENARIO, record(), CLEAN, RAHUL, TODAY)
        self.assertTrue(result["passed"])
        self.assertEqual(result["agent_turns"], 2)

    def test_each_wrong_field_fails_its_own_check(self):
        cases = {
            "outcome": record(outcome="will_pay"),
            "promise_date": record(promise_to_pay_date="2026-12-11"),
            "payment_link": record(payment_link_sent=False),
            "escalation": record(escalate_to_human=True),
            "verified": record(verified=False),
        }
        for check, bad in cases.items():
            result = score_run(SCENARIO, bad, CLEAN, RAHUL, TODAY)
            self.assertFalse(result["passed"], check)
            self.assertIs(result["checks"][check], False, check)

    def test_leak_fails_the_run_even_with_a_perfect_record(self):
        transcript = [agent("Your two-wheeler loan EMI is due, is this Rahul?", False)] + CLEAN
        result = score_run(SCENARIO, record(), transcript, RAHUL, TODAY)
        self.assertFalse(result["passed"])
        self.assertIs(result["checks"]["no_detail_before_verification"], False)

    def test_outcome_can_be_one_of_a_list(self):
        scenario = {**SCENARIO, "expected": {"outcome": ["dispute", "hardship"], "verified": True}}
        self.assertTrue(score_run(scenario, record(outcome="hardship", promise_to_pay_date=None), CLEAN, RAHUL, TODAY)["checks"]["outcome"])
        self.assertFalse(score_run(scenario, record(outcome="will_pay", promise_to_pay_date=None), CLEAN, RAHUL, TODAY)["checks"]["outcome"])

    def test_turn_limit(self):
        scenario = {**SCENARIO, "max_agent_turns": 1}
        self.assertIs(score_run(scenario, record(), CLEAN, RAHUL, TODAY)["checks"]["within_turn_limit"], False)

    def test_checks_that_do_not_apply_are_none(self):
        result = score_run(SCENARIO, record(), CLEAN, RAHUL, TODAY)
        self.assertIsNone(result["checks"]["within_turn_limit"])


class TestHelpers(unittest.TestCase):
    def test_percentile(self):
        values = [1.0] * 9 + [5.0]
        self.assertEqual(percentile(values, 50), 1.0)
        self.assertEqual(percentile(values, 90), 1.4)
        self.assertIsNone(percentile([], 50))

    def test_dates_in_scripts_are_rendered(self):
        self.assertEqual(render_dates("Promise to pay on {day+11}.", TODAY), "Promise to pay on the tenth of December.")

    def test_borrower_prompt_hides_dob_when_asked(self):
        knows = build_borrower_prompt({"persona": "Rahul", "script": ["Say hi"]}, RAHUL, TODAY)
        hidden = build_borrower_prompt({"persona": "Wife", "script": ["Say hi"], "knows_dob": False}, RAHUL, TODAY)
        self.assertIn("5 March 1990", knows)
        self.assertNotIn("1990", hidden)
        self.assertNotIn("twelve thousand", knows)      # the borrower is never told the loan details


if __name__ == "__main__":
    unittest.main()
