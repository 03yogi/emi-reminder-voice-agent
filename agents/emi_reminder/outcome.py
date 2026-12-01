"""The outcome record: what every call must produce.

The LLM proposes a record through the end_call tool. This file decides the
final values. Three fields never come from the LLM at all:
    borrower_id, verified, payment_link_sent
They come from the session, so the record is always true to what happened.
"""

import json
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

# Every value the `outcome` field may take.
OUTCOMES = (
    "will_pay",
    "already_paid",
    "promise_to_pay",
    "hardship",
    "dispute",
    "wrong_number",
    "third_party",
    "callback_requested",
    "stop_requested",
    "verification_failed",
    "no_response",
    "incomplete",          # written by code when a call drops. The LLM cannot choose it.
)
LLM_OUTCOMES = tuple(o for o in OUTCOMES if o != "incomplete")

# These outcomes are about the loan, so the caller must be verified.
NEEDS_VERIFIED = {"will_pay", "already_paid", "promise_to_pay"}

# A callback time only means something when someone is to be called back.
KEEPS_CALLBACK_TIME = {"callback_requested", "third_party", "hardship", "dispute"}

# The assignment requires a human for these, so code forces the flag on.
FORCE_ESCALATE = {"hardship", "dispute"}

MAX_NOTES_CHARS = 300


class OutcomeRejected(Exception):
    """The proposed record breaks a rule. The message goes back to the LLM."""


@dataclass(frozen=True)
class OutcomeRecord:
    borrower_id: str
    verified: bool
    outcome: str
    promise_to_pay_date: str | None   # YYYY-MM-DD
    callback_time: str | None         # free text, such as "tomorrow after 6 pm"
    payment_link_sent: bool
    escalate_to_human: bool
    notes: str


def build_record(
    *,
    # Facts from the session. Never from the LLM.
    borrower_id: str,
    verified: bool,
    payment_link_sent: bool,
    today: date,
    # Proposed by the LLM.
    outcome: str,
    promise_to_pay_date: str | None = None,
    callback_time: str | None = None,
    escalate_to_human: bool = False,
    notes: str = "",
) -> OutcomeRecord:
    """Check the proposal and return the final record, or raise OutcomeRejected."""
    if outcome not in OUTCOMES:
        raise OutcomeRejected(f"Unknown outcome '{outcome}'. Use one of: {', '.join(LLM_OUTCOMES)}.")

    if outcome in NEEDS_VERIFIED and not verified:
        raise OutcomeRejected(
            f"Outcome '{outcome}' needs a verified caller, and this caller is not verified."
        )

    if outcome == "verification_failed" and verified:
        raise OutcomeRejected("This caller is verified. Choose the outcome that matches the call.")

    if outcome == "promise_to_pay":
        if not promise_to_pay_date:
            raise OutcomeRejected("A promise to pay needs a date. Ask the caller for one specific date.")
        try:
            promised = date.fromisoformat(promise_to_pay_date)
        except ValueError:
            raise OutcomeRejected("promise_to_pay_date must be a real date in YYYY-MM-DD form.")
        if promised < today:
            # Seen in evals and in a live call: the LLM says the right day aloud but writes
            # the wrong year. Give it today's date, so it can correct this without
            # bothering the caller.
            raise OutcomeRejected(
                f"The promised date {promise_to_pay_date} is in the past. Today is {today.isoformat()}. "
                "If only the year is wrong, call end_call again with the correct year and do not ask "
                "the caller. Ask the caller only if the day or month is unclear."
            )
    else:
        promise_to_pay_date = None   # a date only means something for a promise

    return OutcomeRecord(
        borrower_id=borrower_id,
        verified=verified,
        outcome=outcome,
        promise_to_pay_date=promise_to_pay_date,
        callback_time=(callback_time or None) if outcome in KEEPS_CALLBACK_TIME else None,
        payment_link_sent=payment_link_sent,
        escalate_to_human=bool(escalate_to_human) or outcome in FORCE_ESCALATE,
        notes=(notes or "").strip()[:MAX_NOTES_CHARS],
    )


def save_record(record: OutcomeRecord, path: Path) -> None:
    """Append the record as one JSON line."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")
