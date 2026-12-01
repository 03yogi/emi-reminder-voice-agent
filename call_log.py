"""Saves one file per call: who was called, everything said, every tool call,
how long each reply took, and the final outcome record.

    calls/20261129-181500-LF-1003.json

The outcome record is also appended to outcomes/outcomes.jsonl by the
session. That file is the short list of results. These files are the full
story of each call, for debugging, the demo, and the evals.

Note for production: a transcript holds what the caller said, including
the date of birth. With mock data that is harmless. Real data would need
masking before it is stored.
"""

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

import config
from agents.emi_reminder.loop import Conversation


def save_call(
    conversation: Conversation,
    *,
    started_at: datetime,
    mode: str = "text",
    model: str | None = None,
    extra: dict | None = None,
) -> Path:
    """`conversation` needs two things: .session and .transcript. The voice layer passes its own object."""
    session = conversation.session
    call_id = f"{started_at:%Y%m%d-%H%M%S}-{session.borrower.borrower_id}"
    agent_seconds = [e["seconds"] for e in conversation.transcript if e["role"] == "agent" and "seconds" in e]

    log = {
        "call_id": call_id,
        "mode": mode,                       # "text" now. "voice" on day 2.
        "model": model or config.LLM_MODEL,
        "borrower_id": session.borrower.borrower_id,
        "borrower_name": session.borrower.name,
        "started_at": started_at.isoformat(timespec="seconds"),
        "ended_at": datetime.now().isoformat(timespec="seconds"),
        "agent_turns": sum(1 for e in conversation.transcript if e["role"] == "agent"),
        "verify_attempts": session.verify_attempts,
        "reply_seconds": agent_seconds,     # time the agent took for each reply
        "outcome_record": asdict(session.record) if session.record else None,
        **(extra or {}),                    # voice adds vendors and per-stage latency here
        "transcript": conversation.transcript,
    }

    config.CALLS_DIR.mkdir(parents=True, exist_ok=True)
    path = config.CALLS_DIR / f"{call_id}.json"
    path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    return path
