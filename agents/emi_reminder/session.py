"""One call's state, the verification gate, and the three tool handlers.

A new CallSession is created for every call. It holds the hard facts:
    verified, verify_attempts, locked, payment_link_sent, ended
The LLM can never write these. It can only call a tool, and the tool
handler decides what changes.

THE GATE: the borrower's loan details leave this object in one place only,
the "verified" result of verify_identity. Before that, the LLM does not
have them, so it cannot reveal them.
"""

import asyncio
import random
from datetime import date
from pathlib import Path

import config

from .borrowers import Borrower
from .language import HINTS, detect_language, hint_for
from .outcome import OutcomeRecord, OutcomeRejected, build_record, save_record
from .spoken_date import numbers_said, parts_not_said
from .speech import spoken_amount, spoken_date, spoken_date_hinglish, spoken_digits


# Outcomes where the caller intends to pay, so the payment link is relevant.
PAYING_OUTCOMES = {"will_pay", "promise_to_pay"}


class CallSession:
    def __init__(
        self,
        borrower: Borrower,
        *,
        today: date | None = None,
        outcomes_file: Path | None = None,
        link_delay: tuple[float, float] | None = None,
        link_force_fail: bool | None = None,
        require_spoken_date: bool | None = None,
        hindi_script: str = "roman",        # voice calls pass "devanagari"
    ):
        self.borrower = borrower
        self.today = today or date.today()
        self._outcomes_file = outcomes_file or config.OUTCOMES_FILE
        self._link_delay = config.PAYMENT_LINK_DELAY_SECONDS if link_delay is None else link_delay
        self._link_force_fail = (
            config.PAYMENT_LINK_FORCE_FAIL if link_force_fail is None else link_force_fail
        )

        self._require_spoken_date = (
            config.REQUIRE_SPOKEN_DATE if require_spoken_date is None else require_spoken_date
        )
        # What the caller really said before verification. The loop or the voice layer
        # feeds this through heard(). The LLM cannot write it.
        self._heard: list[str] = []
        self.spoken_date_rejections = 0
        # The language the caller is using now. Starts from the record, then follows the caller.
        self.language = borrower.preferred_language if borrower.preferred_language in HINTS else "en"
        self.language_switches = 0
        self._hindi_script = hindi_script

        # Hard facts. Only the tool handlers below change these.
        self.verified = False
        self.verify_attempts = 0
        self.locked = False
        self.payment_link_sent = False
        self.payment_link_attempted = False   # the tool was tried, even if it failed
        self.caller_gone = False              # set by the loop when the caller hangs up
        self.ended = False
        self.record: OutcomeRecord | None = None

    # ------------------------------------------------------------------ entry
    async def call_tool(self, name: str, args: dict | None = None) -> dict:
        """Run a tool the LLM asked for. Always returns a result, never raises.

        A crash here would mean silence on the call, so every problem comes
        back as a result the LLM can read and recover from.
        """
        result = await self._run_tool(name, args or {})
        if config.LANGUAGE_HINTS:
            # The reply after a tool has no caller turn next to it, so the hint rides on the result.
            result["language"] = self.answer_in
        return result

    async def _run_tool(self, name: str, args: dict) -> dict:
        if self.ended:
            return {"status": "error", "message": "The call has ended. No more tools can run."}
        try:
            if name == "verify_identity":
                return self.verify_identity(**args)
            if name == "send_payment_link":
                return await self.send_payment_link(**args)
            if name == "end_call":
                return self.end_call(**args)
        except TypeError as e:   # the LLM sent wrong or missing arguments
            return {"status": "error", "message": f"Bad arguments for {name}: {e}"}
        return {"status": "error", "message": f"There is no tool named '{name}'."}

    # ------------------------------------------------------- what was heard
    def heard(self, caller_text: str) -> None:
        """Record the caller's own words. Called for every caller turn, in text and in voice."""
        if not self.verified:
            self._heard.append(caller_text)

    def heard_a_number(self) -> bool:
        """Has the caller said any number or month yet? If not, a date of birth can only be a guess."""
        return bool(numbers_said(" ".join(self._heard)))

    def language_hint(self, caller_text: str) -> str | None:
        """Follow the caller's language. Returns a one-line hint for the LLM, or None.

        Every caller turn gets the hint, in either language. A small model drifts
        if it is told only once. A short reply such as "yes" keeps the current language.
        """
        if not config.LANGUAGE_HINTS:
            return None
        detected = detect_language(caller_text)
        if detected is not None and detected != self.language:
            self.language = detected
            self.language_switches += 1
        return self.answer_in

    @property
    def answer_in(self) -> str:
        """The language instruction for the LLM, right now."""
        return hint_for(self.language, self._hindi_script)

    # ----------------------------------------------------------------- tool 1
    def verify_identity(self, date_of_birth: str) -> dict:
        """Compare the spoken date of birth with the record. Opens the gate on a match."""
        if self.verified:
            return {"status": "verified", "loan": self._loan_details()}
        if self.locked:
            return self._locked_result()

        try:
            given = date.fromisoformat(str(date_of_birth))
            if not (date(1900, 1, 1) <= given <= self.today):
                raise ValueError
        except ValueError:
            # Not a usable date, so it does not count as an attempt.
            return {
                "status": "invalid",
                "instruction": "That was not a complete date. Ask for the day, month and year again.",
            }

        if self._require_spoken_date:
            missing = parts_not_said(given, " ".join(self._heard))
            if missing:
                # The LLM filled in a part of the date that the caller never said.
                self.spoken_date_rejections += 1
                if self.spoken_date_rejections > config.SPOKEN_DATE_FREE_RETRIES:
                    return self._wrong_attempt()        # fail closed. Never loop for ever.
                return {
                    "status": "incomplete",
                    "not_heard": missing,
                    "instruction": (
                        f"The caller has not said the {' or the '.join(missing)} yet. Do not guess it. "
                        "Ask the caller for that part only, then call verify_identity again."
                    ),
                }

        if given == self.borrower.dob:
            self.verified = True
            return {"status": "verified", "loan": self._loan_details()}

        return self._wrong_attempt()

    def _wrong_attempt(self) -> dict:
        self.verify_attempts += 1
        if self.verify_attempts >= config.MAX_VERIFY_ATTEMPTS:
            self.locked = True
            return self._locked_result()
        return {
            "status": "not_matched",
            "attempts_left": config.MAX_VERIFY_ATTEMPTS - self.verify_attempts,
            "instruction": "Do not say what was wrong. Ask once more for the full date of birth.",
        }

    def _locked_result(self) -> dict:
        return {
            "status": "locked",
            "instruction": (
                "Verification failed. Share nothing about the loan. Say you could not verify "
                "the details, suggest contacting Lumen Finance support, then call end_call "
                "with outcome verification_failed."
            ),
        }

    def _loan_details(self) -> dict:
        """THE GATE. The only place loan details leave the session."""
        b = self.borrower
        return {
            "loan_type": b.loan_type,
            "status": b.status,                                   # upcoming / due_today / overdue
            "emi_amount": spoken_amount(b.emi_amount),
            "due_date": spoken_date(b.due_date(self.today), today=self.today),
            "due_date_in_a_hindi_sentence": spoken_date_hinglish(b.due_date(self.today)),
            "days_until_due": max(0, b.due_offset_days),
            "days_overdue": b.days_overdue,
            "late_fee": spoken_amount(b.late_fee) if b.late_fee else None,
            "total_due": spoken_amount(b.total_due),
        }

    # ----------------------------------------------------------------- tool 2
    async def send_payment_link(self) -> dict:
        """Mock SMS payment link. Slow on purpose, so we can test fillers."""
        if not self.verified:
            return {"status": "refused", "message": "The caller is not verified. No link can be sent."}
        if self.payment_link_sent:
            return {"status": "already_sent", "message": "The link was already sent on this call."}

        self.payment_link_attempted = True
        await asyncio.sleep(random.uniform(*self._link_delay))

        if self._link_force_fail:
            return {
                "status": "failed",
                "instruction": "Apologise briefly. Say the team will send the link shortly. Do not retry.",
            }
        self.payment_link_sent = True
        return {
            "status": "sent",
            "sent_to": f"the registered mobile number ending in {spoken_digits(self.borrower.phone_last4)}",
        }

    # ----------------------------------------------------------------- tool 3
    def end_call(
        self,
        outcome: str,
        promise_to_pay_date: str | None = None,
        callback_time: str | None = None,
        escalate_to_human: bool = False,
        payment_link_offered: bool = False,
        notes: str = "",
    ) -> dict:
        """Check and save the outcome record. The call ends after the goodbye."""
        if self.caller_gone:
            notes = f"{notes} [Recorded after the caller hung up.]".strip()
        try:
            record = build_record(
                borrower_id=self.borrower.borrower_id,
                verified=self.verified,
                payment_link_sent=self.payment_link_sent,
                today=self.today,
                outcome=outcome,
                promise_to_pay_date=promise_to_pay_date,
                callback_time=callback_time,
                escalate_to_human=escalate_to_human,
                notes=notes,
            )
        except OutcomeRejected as e:
            # The call stays open, so the agent can fix the problem with the caller.
            return {"status": "rejected", "message": str(e)}

        # Checklist rule. A caller who intends to pay must be offered the link
        # before the call closes. The agent has to state that it did.
        link_was_raised = self.payment_link_attempted or payment_link_offered
        if record.outcome in PAYING_OUTCOMES and not link_was_raised and not self.caller_gone:
            return {
                "status": "rejected",
                "message": (
                    "The caller intends to pay, but the payment link was not offered. Offer it now. "
                    "If the caller already said they do not want it, call end_call again with "
                    "payment_link_offered set to true."
                ),
            }

        self._finish(record)
        return {"status": "saved", "instruction": "Say a one-sentence goodbye. The call then ends."}

    # ------------------------------------------------------------- call drops
    def finalize(self, reason: str = "Call ended before an outcome was recorded.") -> OutcomeRecord:
        """Make sure every call leaves a record, even when the caller hangs up early."""
        if not self.ended:
            self._finish(
                build_record(
                    borrower_id=self.borrower.borrower_id,
                    verified=self.verified,
                    payment_link_sent=self.payment_link_sent,
                    today=self.today,
                    outcome="incomplete",
                    notes=reason,
                )
            )
        return self.record

    def _finish(self, record: OutcomeRecord) -> None:
        save_record(record, self._outcomes_file)
        self.record = record
        self.ended = True
