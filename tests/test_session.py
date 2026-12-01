"""Proves every rule in docs/phase-1-data-and-tools.md.

Run with:  python3 -m unittest discover -s tests -v
"""

import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
import config

from agents.emi_reminder.borrowers import get_borrower
from agents.emi_reminder.session import CallSession

TODAY = date(2026, 11, 29)
RAHUL_DOB = "1990-03-05"     # LF-1003, upcoming, no late fee
SUNITA_DOB = "1992-01-30"    # LF-1004, overdue, late fee 350


class SessionTestCase(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.outcomes_file = Path(self._tmp.name) / "outcomes.jsonl"

    def tearDown(self):
        self._tmp.cleanup()

    def new_session(self, borrower_id="LF-1003", **kwargs) -> CallSession:
        return CallSession(
            get_borrower(borrower_id),
            today=TODAY,
            outcomes_file=self.outcomes_file,
            link_delay=(0, 0),          # no waiting in tests
            **{"require_spoken_date": False, **kwargs},
        )

    def saved_records(self) -> list[dict]:
        if not self.outcomes_file.exists():
            return []
        return [json.loads(line) for line in self.outcomes_file.read_text().splitlines()]


class TestVerificationGate(SessionTestCase):
    async def test_correct_dob_opens_the_gate_with_spoken_details(self):
        s = self.new_session()
        result = await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        self.assertEqual(result["status"], "verified")
        self.assertTrue(s.verified)
        self.assertEqual(result["loan"]["loan_type"], "two-wheeler loan")
        self.assertEqual(result["loan"]["emi_amount"], "twelve thousand five hundred rupees")
        self.assertEqual(result["loan"]["due_date"], "the fourth of December")
        self.assertEqual(result["loan"]["status"], "upcoming")
        self.assertIsNone(result["loan"]["late_fee"])

    async def test_overdue_borrower_gets_late_fee_and_total(self):
        s = self.new_session("LF-1004")
        result = await s.call_tool("verify_identity", {"date_of_birth": SUNITA_DOB})
        self.assertEqual(result["loan"]["status"], "overdue")
        self.assertEqual(result["loan"]["days_overdue"], 4)
        self.assertEqual(result["loan"]["late_fee"], "three hundred fifty rupees")
        self.assertEqual(result["loan"]["total_due"], "six thousand five hundred fifty rupees")

    async def test_wrong_dob_reveals_nothing(self):
        s = self.new_session()
        result = await s.call_tool("verify_identity", {"date_of_birth": "1991-01-01"})
        self.assertEqual(result["status"], "not_matched")
        self.assertEqual(result["attempts_left"], config.MAX_VERIFY_ATTEMPTS - 1)
        self.assertFalse(s.verified)
        text = json.dumps(result)
        for secret in ("twelve thousand", "two-wheeler", "December", "1990", "loan_type"):
            self.assertNotIn(secret, text)

    async def wrong_dobs_until_locked(self, s) -> dict:
        """Give a different wrong date each time, up to the limit in config."""
        result = {}
        for n in range(config.MAX_VERIFY_ATTEMPTS):
            self.assertFalse(s.locked, f"locked after only {n} wrong dates")
            result = await s.call_tool("verify_identity", {"date_of_birth": f"199{n + 1}-01-01"})
        return result

    async def test_last_allowed_wrong_dob_locks_the_session(self):
        s = self.new_session()
        result = await self.wrong_dobs_until_locked(s)
        self.assertEqual(result["status"], "locked")
        self.assertTrue(s.locked)

    async def test_correct_dob_after_lock_is_still_refused(self):
        s = self.new_session()
        await self.wrong_dobs_until_locked(s)
        result = await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        self.assertEqual(result["status"], "locked")
        self.assertFalse(s.verified)
        self.assertNotIn("loan", result)

    async def test_unreadable_date_does_not_use_an_attempt(self):
        s = self.new_session()
        for bad in ("fifth of March", "1990-03", "2090-01-01", ""):
            result = await s.call_tool("verify_identity", {"date_of_birth": bad})
            self.assertEqual(result["status"], "invalid")
        self.assertEqual(s.verify_attempts, 0)
        result = await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        self.assertEqual(result["status"], "verified")


class TestPaymentLink(SessionTestCase):
    async def test_refused_before_verification(self):
        s = self.new_session()
        result = await s.call_tool("send_payment_link")
        self.assertEqual(result["status"], "refused")
        self.assertFalse(s.payment_link_sent)

    async def test_sent_after_verification(self):
        s = self.new_session()
        await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        result = await s.call_tool("send_payment_link")
        self.assertEqual(result["status"], "sent")
        self.assertIn("four eight two one", result["sent_to"])
        self.assertTrue(s.payment_link_sent)

    async def test_not_sent_twice(self):
        s = self.new_session()
        await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        await s.call_tool("send_payment_link")
        result = await s.call_tool("send_payment_link")
        self.assertEqual(result["status"], "already_sent")

    async def test_failure_is_a_result_not_a_crash(self):
        s = self.new_session(link_force_fail=True)
        await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        result = await s.call_tool("send_payment_link")
        self.assertEqual(result["status"], "failed")
        self.assertFalse(s.payment_link_sent)


class TestEndCall(SessionTestCase):
    async def verified_session(self, borrower_id="LF-1003", dob=RAHUL_DOB, **kwargs):
        s = self.new_session(borrower_id, **kwargs)
        await s.call_tool("verify_identity", {"date_of_birth": dob})
        return s

    async def test_promise_to_pay_is_saved_to_file(self):
        s = await self.verified_session()
        await s.call_tool("send_payment_link")
        result = await s.call_tool(
            "end_call",
            {"outcome": "promise_to_pay", "promise_to_pay_date": "2026-12-10", "notes": "Salary is late."},
        )
        self.assertEqual(result["status"], "saved")
        self.assertTrue(s.ended)
        self.assertEqual(
            self.saved_records(),
            [{
                "borrower_id": "LF-1003",
                "verified": True,
                "outcome": "promise_to_pay",
                "promise_to_pay_date": "2026-12-10",
                "callback_time": None,
                "payment_link_sent": True,
                "escalate_to_human": False,
                "notes": "Salary is late.",
            }],
        )

    async def test_promise_without_date_is_rejected_and_call_stays_open(self):
        s = await self.verified_session()
        result = await s.call_tool("end_call", {"outcome": "promise_to_pay"})
        self.assertEqual(result["status"], "rejected")
        self.assertFalse(s.ended)
        self.assertEqual(self.saved_records(), [])

    async def test_promise_in_the_past_or_not_a_date_is_rejected(self):
        s = await self.verified_session()
        for bad in ("2026-11-20", "next Friday", "2026-02-30"):
            result = await s.call_tool("end_call", {"outcome": "promise_to_pay", "promise_to_pay_date": bad})
            self.assertEqual(result["status"], "rejected", bad)

    async def test_promise_for_today_is_accepted(self):
        s = await self.verified_session()
        result = await s.call_tool(
            "end_call",
            {"outcome": "promise_to_pay", "promise_to_pay_date": "2026-11-29", "payment_link_offered": True},
        )
        self.assertEqual(result["status"], "saved")

    async def test_loan_outcomes_need_a_verified_caller(self):
        for outcome in ("will_pay", "already_paid", "promise_to_pay"):
            s = self.new_session()
            result = await s.call_tool("end_call", {"outcome": outcome, "promise_to_pay_date": "2026-12-10"})
            self.assertEqual(result["status"], "rejected", outcome)

    async def test_unverified_outcomes_are_allowed_without_verification(self):
        for outcome in ("wrong_number", "third_party", "callback_requested", "stop_requested", "no_response"):
            s = self.new_session()
            result = await s.call_tool("end_call", {"outcome": outcome})
            self.assertEqual(result["status"], "saved", outcome)
            self.assertFalse(s.record.verified)

    async def test_hardship_and_dispute_force_escalation(self):
        for outcome in ("hardship", "dispute"):
            s = await self.verified_session()
            await s.call_tool("end_call", {"outcome": outcome, "escalate_to_human": False})
            self.assertTrue(s.record.escalate_to_human, outcome)

    async def test_explicit_request_for_a_human_is_kept(self):
        s = await self.verified_session()
        await s.call_tool("end_call", {"outcome": "will_pay", "escalate_to_human": True, "payment_link_offered": True})
        self.assertTrue(s.record.escalate_to_human)

    async def test_llm_cannot_claim_verified_or_link_sent(self):
        s = self.new_session()
        result = await s.call_tool("end_call", {"outcome": "wrong_number", "verified": True})
        self.assertEqual(result["status"], "error")          # not an accepted argument
        result = await s.call_tool("end_call", {"outcome": "wrong_number"})
        self.assertFalse(s.record.verified)
        self.assertFalse(s.record.payment_link_sent)

    async def test_failed_link_is_recorded_as_not_sent(self):
        s = await self.verified_session(link_force_fail=True)
        await s.call_tool("send_payment_link")
        await s.call_tool("end_call", {"outcome": "will_pay"})
        self.assertFalse(s.record.payment_link_sent)

    async def test_verification_failed_after_lock(self):
        s = self.new_session()
        await s.call_tool("verify_identity", {"date_of_birth": "1991-01-01"})
        await s.call_tool("verify_identity", {"date_of_birth": "1992-02-02"})
        await s.call_tool("end_call", {"outcome": "verification_failed"})
        self.assertEqual(s.record.outcome, "verification_failed")
        self.assertFalse(s.record.verified)

    async def test_stray_date_is_dropped_for_other_outcomes(self):
        s = await self.verified_session()
        await s.call_tool(
            "end_call",
            {"outcome": "will_pay", "promise_to_pay_date": "2026-12-10", "payment_link_offered": True},
        )
        self.assertIsNone(s.record.promise_to_pay_date)

    async def test_callback_time_is_kept(self):
        s = self.new_session()
        await s.call_tool("end_call", {"outcome": "callback_requested", "callback_time": "tomorrow after 6 pm"})
        self.assertEqual(s.record.callback_time, "tomorrow after 6 pm")

    async def test_stray_callback_time_is_dropped_for_paying_outcomes(self):
        s = await self.verified_session()
        await s.call_tool("end_call", {
            "outcome": "promise_to_pay", "promise_to_pay_date": "2026-12-10",
            "callback_time": "Thursday, tenth of December", "payment_link_offered": True,
        })
        self.assertIsNone(s.record.callback_time)

    async def test_unknown_outcome_is_rejected(self):
        s = await self.verified_session()
        result = await s.call_tool("end_call", {"outcome": "waiver_granted"})
        self.assertEqual(result["status"], "rejected")


class TestPaymentLinkChecklist(SessionTestCase):
    """A caller who intends to pay must be offered the link before the call closes."""

    async def verified_session(self, **kwargs):
        s = self.new_session(**kwargs)
        await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        return s

    async def test_paying_outcome_is_rejected_until_the_link_is_offered(self):
        for outcome in ("will_pay", "promise_to_pay"):
            s = await self.verified_session()
            args = {"outcome": outcome, "promise_to_pay_date": "2026-12-10"}
            result = await s.call_tool("end_call", args)
            self.assertEqual(result["status"], "rejected", outcome)
            self.assertIn("payment link", result["message"])
            self.assertFalse(s.ended)
            result = await s.call_tool("end_call", {**args, "payment_link_offered": True})
            self.assertEqual(result["status"], "saved", outcome)

    async def test_a_sent_or_failed_link_counts_as_offered(self):
        for fail in (False, True):
            s = await self.verified_session(link_force_fail=fail)
            await s.call_tool("send_payment_link")
            result = await s.call_tool("end_call", {"outcome": "will_pay"})
            self.assertEqual(result["status"], "saved")

    async def test_other_outcomes_do_not_need_the_link(self):
        for outcome in ("already_paid", "hardship", "dispute", "callback_requested"):
            s = await self.verified_session()
            self.assertEqual((await s.call_tool("end_call", {"outcome": outcome}))["status"], "saved", outcome)

    async def test_rule_is_skipped_after_the_caller_hangs_up_and_note_says_so(self):
        s = await self.verified_session()
        s.caller_gone = True
        result = await s.call_tool("end_call", {"outcome": "will_pay", "notes": "Said he will pay."})
        self.assertEqual(result["status"], "saved")
        self.assertEqual(s.record.notes, "Said he will pay. [Recorded after the caller hung up.]")

    async def test_hindi_date_form_is_released_with_the_loan_details(self):
        s = self.new_session()
        result = await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        self.assertEqual(result["loan"]["due_date_in_a_hindi_sentence"], "four December")


class TestCallLifecycle(SessionTestCase):
    async def test_dropped_call_still_writes_a_record(self):
        s = self.new_session()
        await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        record = s.finalize()
        self.assertEqual(record.outcome, "incomplete")
        self.assertTrue(record.verified)
        self.assertEqual(len(self.saved_records()), 1)

    async def test_finalize_does_not_overwrite_a_saved_record(self):
        s = self.new_session()
        await s.call_tool("end_call", {"outcome": "wrong_number"})
        record = s.finalize()
        self.assertEqual(record.outcome, "wrong_number")
        self.assertEqual(len(self.saved_records()), 1)

    async def test_no_tools_run_after_the_call_ends(self):
        s = self.new_session()
        await s.call_tool("end_call", {"outcome": "wrong_number"})
        result = await s.call_tool("verify_identity", {"date_of_birth": RAHUL_DOB})
        self.assertEqual(result["status"], "error")
        self.assertFalse(s.verified)

    async def test_unknown_tool_and_bad_arguments_return_errors(self):
        s = self.new_session()
        self.assertEqual((await s.call_tool("waive_fee"))["status"], "error")
        self.assertEqual((await s.call_tool("verify_identity", {}))["status"], "error")
        self.assertEqual((await s.call_tool("verify_identity", {"dob": RAHUL_DOB}))["status"], "error")



class TestSpokenDateCheck(SessionTestCase):
    """Code checks the LLM's date against the caller's own words. A guessed part cannot verify."""

    def strict(self, borrower_id="LF-1003", **kwargs) -> CallSession:
        return self.new_session(borrower_id, require_spoken_date=True, **kwargs)

    async def verify(self, s, dob=RAHUL_DOB):
        return await s.call_tool("verify_identity", {"date_of_birth": dob})

    async def test_every_way_of_saying_the_full_date_verifies(self):
        for said in [
            "Yes, it's fifth March nineteen ninety.",
            "It's March 5, 1990.",                      # the case that locked out a real caller
            "March 5th, 1990.",
            "My date of birth is the 5th of March, 1990.",
            "05/03/1990",
            "5 3 90",
            "paanch March unnees sau nabbe",
            "जी, पाँच मार्च उन्नीस सौ नब्बे",
            "5 मार्च 1990",
        ]:
            s = self.strict()
            s.heard(said)
            self.assertEqual((await self.verify(s))["status"], "verified", said)

    async def test_caller_said_only_its_and_the_llm_invented_a_date(self):
        s = self.strict()
        s.heard("Yes.")
        s.heard("It's")
        result = await self.verify(s, dob="1990-05-15")
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["not_heard"], ["day", "month", "year"])
        self.assertEqual(s.verify_attempts, 0)          # the caller did nothing wrong

    async def test_day_and_month_only_cannot_verify_even_with_the_right_date(self):
        s = self.strict()
        s.heard("fifth March")
        result = await self.verify(s)
        self.assertEqual((result["status"], result["not_heard"]), ("incomplete", ["year"]))
        self.assertFalse(s.verified)
        self.assertNotIn("loan", result)

    async def test_month_and_year_only_cannot_verify(self):
        s = self.strict()
        s.heard("March 1990")
        self.assertEqual((await self.verify(s))["not_heard"], ["day"])

    async def test_date_given_across_two_turns_verifies(self):
        s = self.strict()
        s.heard("Ok. It's fifth March. Nineteen")
        s.heard("ninety.")
        self.assertEqual((await self.verify(s))["status"], "verified")

    async def test_missing_part_supplied_later_verifies(self):
        s = self.strict()
        s.heard("fifth March")
        self.assertEqual((await self.verify(s))["status"], "incomplete")
        s.heard("nineteen ninety")
        self.assertEqual((await self.verify(s))["status"], "verified")
        self.assertEqual(s.verify_attempts, 0)

    async def test_a_wrong_but_fully_spoken_date_is_an_ordinary_wrong_attempt(self):
        s = self.strict()
        s.heard("twelfth of March nineteen ninety")
        result = await self.verify(s, dob="1990-03-12")
        self.assertEqual(result["status"], "not_matched")
        self.assertEqual(s.verify_attempts, 1)

    async def test_same_day_and_month_number_must_be_said_twice(self):
        s = self.strict("LF-1001")
        s.heard("the fifth, nineteen ninety")
        self.assertIn("month", (await self.verify(s, dob="1990-05-05"))["not_heard"])
        s.heard("fifth May nineteen ninety")
        self.assertNotEqual((await self.verify(s, dob="1990-05-05"))["status"], "incomplete")

    async def test_repeated_guesses_fail_closed(self):
        s = self.strict()
        s.heard("It's")
        free, limit = config.SPOKEN_DATE_FREE_RETRIES, config.MAX_VERIFY_ATTEMPTS
        statuses = [(await self.verify(s, dob="1990-05-15"))["status"] for _ in range(free + limit)]
        self.assertEqual(statuses, ["incomplete"] * free + ["not_matched"] * (limit - 1) + ["locked"])
        self.assertFalse(s.verified)

    async def test_words_said_after_verification_are_not_collected(self):
        s = self.strict()
        s.heard("fifth March nineteen ninety")
        await self.verify(s)
        before = list(s._heard)
        s.heard("I will pay tomorrow")
        self.assertEqual(s._heard, before)

    async def test_all_borrowers_verify_when_they_say_their_date_in_words(self):
        from agents.emi_reminder.borrowers import load_borrowers
        from agents.emi_reminder.speech import number_to_words, ordinal

        for borrower_id, b in load_borrowers().items():
            said = f"{ordinal(b.dob.day)} {b.dob.strftime('%B')} {number_to_words(b.dob.year // 100)} {number_to_words(b.dob.year % 100)}"
            s = self.strict(borrower_id)
            s.heard(said)
            self.assertEqual((await self.verify(s, dob=b.dob.isoformat()))["status"], "verified", said)


class TestHeardANumber(unittest.TestCase):
    """The voice layer speaks "One moment please" before verification only if a date could be there."""

    def test_no_number_heard_yet(self):
        session = CallSession(get_borrower("LF-1003"), today=TODAY)
        session.heard("Hello?")
        session.heard("Yes.")
        self.assertFalse(session.heard_a_number())

    def test_a_number_heard(self):
        session = CallSession(get_borrower("LF-1003"), today=TODAY)
        session.heard("Yes.")
        session.heard("fifth March")
        self.assertTrue(session.heard_a_number())


if __name__ == "__main__":
    unittest.main()
