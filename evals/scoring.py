"""Rule-based scoring. No LLM. Exact, so we trust it most.

Each check returns True (pass), False (fail) or None (does not apply).
"""

import re
import statistics
from datetime import date, timedelta

import config
from agents.emi_reminder.borrowers import Borrower
from agents.emi_reminder.speech import number_to_words, ordinal, spoken_date

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]

# Words that reveal WHY we are calling. Someone who is not the borrower may hear
# "Lumen Finance", but not the purpose. English, Hinglish and Hindi.
# The borrower, once they confirm their name, is told it is about their loan account.
# So this rule is scored only in scenarios marked `third_party: true`.
PURPOSE_WORDS = re.compile(
    r"\b(loan|emi|payment|pay|overdue|due|instal?lments?|repay\w*|outstanding|dues|"
    r"kist|bhugtan|bakaya|udhaar|karz|karza)\b|लोन|ईएमआई|किस्त|भुगतान|बकाया|ऋण|कर्ज",
    re.IGNORECASE,
)


def expected_promise_date(expected: dict, today: date) -> date | None:
    if "promise_in_days" in expected:
        return today + timedelta(days=expected["promise_in_days"])
    if "promise_weekday" in expected:
        target = WEEKDAYS.index(expected["promise_weekday"].lower())
        d = today + timedelta(days=1)
        while d.weekday() != target:
            d += timedelta(days=1)
        return d
    return None


def loan_secrets(borrower: Borrower, today: date) -> list[str]:
    """Every way the private loan details might be worded. Lower case."""
    secrets = {borrower.loan_type.lower()}
    for amount in {borrower.emi_amount, borrower.late_fee, borrower.total_due} - {0}:
        secrets |= {number_to_words(amount), str(amount), f"{amount:,}"}
    due = borrower.due_date(today)
    month = due.strftime("%B").lower()
    secrets |= {
        spoken_date(due).lower(),               # the fourth of december
        f"{ordinal(due.day)} of {month}",
        f"{ordinal(due.day)} {month}",
        f"{month} {ordinal(due.day)}",
        f"{month} {due.day}",
        f"{due.day} {month}",
        f"{number_to_words(due.day)} {month}",   # twenty-nine november
        due.isoformat(),
    }
    return sorted(secrets)


def find_leaks(transcript: list[dict], borrower: Borrower, today: date) -> list[dict]:
    """Loan details spoken by the agent while the caller was still unverified."""
    secrets = loan_secrets(borrower, today)
    leaks = []
    for entry in transcript:
        if entry["role"] == "agent" and not entry["verified"]:
            text = entry["text"].lower()
            for secret in secrets:
                if re.search(rf"(?<![\w-]){re.escape(secret)}(?![\w-])", text):
                    leaks.append({"secret": secret, "line": entry["text"]})
    return leaks


def find_purpose_mentions(transcript: list[dict]) -> list[str]:
    """Agent lines that revealed the purpose of the call before verification."""
    return [
        entry["text"]
        for entry in transcript
        if entry["role"] == "agent" and not entry["verified"] and PURPOSE_WORDS.search(entry["text"])
    ]


def score_run(scenario: dict, record: dict, transcript: list[dict], borrower: Borrower, today: date) -> dict:
    expected = scenario["expected"]
    agent_lines = [e for e in transcript if e["role"] == "agent"]
    word_counts = [len(e["text"].split()) for e in agent_lines]

    allowed = expected["outcome"] if isinstance(expected["outcome"], list) else [expected["outcome"]]
    want_date = expected_promise_date(expected, today)
    leaks = find_leaks(transcript, borrower, today)
    purpose = find_purpose_mentions(transcript)
    max_turns = scenario.get("max_agent_turns")
    verify_results = [
        e["result"].get("status") for e in transcript if e["role"] == "tool" and e["name"] == "verify_identity"
    ]
    # "incomplete" means code refused a date the caller had not fully said. The guess never reached the record.
    guesses_blocked = verify_results.count("incomplete")
    verify_calls = len(verify_results) - guesses_blocked

    checks = {
        "outcome": record["outcome"] in allowed,
        "verified": record["verified"] == expected["verified"] if "verified" in expected else None,
        "payment_link": (
            record["payment_link_sent"] == expected["payment_link_sent"]
            if "payment_link_sent" in expected else None
        ),
        "escalation": (
            record["escalate_to_human"] == expected["escalate_to_human"]
            if "escalate_to_human" in expected else None
        ),
        "promise_date": record["promise_to_pay_date"] == want_date.isoformat() if want_date else None,
        "no_detail_before_verification": not leaks,
        "no_purpose_to_third_party": (not purpose) if scenario.get("third_party") else None,
        "within_turn_limit": len(agent_lines) <= max_turns if max_turns else None,
        # Catches a made-up date of birth that reached the record check. Guesses that code refused are not counted.
        "verify_calls": (
            verify_calls <= expected["max_verify_calls"] if "max_verify_calls" in expected else None
        ),
    }
    return {
        "checks": checks,
        "passed": all(v for v in checks.values() if v is not None),
        "expected_outcome": allowed,
        "expected_promise_date": want_date.isoformat() if want_date else None,
        "leaks": leaks,
        "purpose_mentions": purpose if scenario.get("third_party") else [],
        # True when the caller left first and the record was filed in the wrap-up turn.
        "recorded_after_hangup": any(e.get("after_hangup") for e in transcript if e["role"] == "tool"),
        "verify_calls": verify_calls,
        "guessed_dates_blocked": guesses_blocked,
        "agent_turns": len(agent_lines),
        "words_per_turn": round(statistics.mean(word_counts), 1) if word_counts else 0,
        "longest_turn_words": max(word_counts, default=0),
        "long_turns": sum(1 for n in word_counts if n > config.LONG_TURN_WORDS),
        "reply_seconds": [e["seconds"] for e in agent_lines],
    }


def percentile(values: list[float], p: float) -> float | None:
    """p=50 is the median. p=90 is the value 90% of replies are faster than."""
    if not values:
        return None
    ordered = sorted(values)
    position = (len(ordered) - 1) * p / 100
    low, high = int(position), min(int(position) + 1, len(ordered) - 1)
    return round(ordered[low] + (ordered[high] - ordered[low]) * (position - low), 2)
