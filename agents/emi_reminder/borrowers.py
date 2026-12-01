"""Mock borrower data.

The file stores `due_offset_days` (days from today) instead of a fixed due
date. The due date is worked out when a call starts, so the demo data is
always current, whatever day we run it.
"""

import json
from dataclasses import dataclass
from datetime import date, timedelta

import config


@dataclass(frozen=True)
class Borrower:
    borrower_id: str
    name: str
    dob: date                  # verification factor. Never sent to the LLM.
    phone_last4: str
    loan_type: str
    emi_amount: int            # rupees
    due_offset_days: int       # negative means overdue
    late_fee: int              # rupees. Zero when not overdue.
    preferred_language: str    # "en" or "hi"

    def due_date(self, today: date) -> date:
        return today + timedelta(days=self.due_offset_days)

    @property
    def days_overdue(self) -> int:
        return max(0, -self.due_offset_days)

    @property
    def status(self) -> str:
        if self.due_offset_days < 0:
            return "overdue"
        if self.due_offset_days == 0:
            return "due_today"
        return "upcoming"

    @property
    def total_due(self) -> int:
        return self.emi_amount + self.late_fee


def load_borrowers() -> dict[str, Borrower]:
    """Read the data file. Returns borrowers keyed by borrower_id."""
    rows = json.loads(config.BORROWERS_FILE.read_text(encoding="utf-8"))
    borrowers = {}
    for row in rows:
        row["dob"] = date.fromisoformat(row["dob"])
        borrowers[row["borrower_id"]] = Borrower(**row)
    return borrowers


def get_borrower(borrower_id: str) -> Borrower:
    borrowers = load_borrowers()
    if borrower_id not in borrowers:
        raise KeyError(f"No borrower with id {borrower_id}")
    return borrowers[borrower_id]
