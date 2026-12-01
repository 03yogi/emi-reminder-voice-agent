"""Talk to Asha in text. You type as the borrower.

    .venv/bin/python chat.py              call Rahul Sharma (LF-1003)
    .venv/bin/python chat.py LF-1004      call another borrower
    .venv/bin/python chat.py --list       show all borrowers
    .venv/bin/python chat.py LF-1003 --fail-link    make the payment link fail

Press Ctrl+C or type /hangup to hang up.
Tool calls are shown in grey, so you can see what the agent does behind the voice.
"""

import asyncio
import json
import sys
from dataclasses import asdict
from datetime import datetime

from dotenv import load_dotenv

import config
from call_log import save_call
from agents.emi_reminder.borrowers import get_borrower, load_borrowers
from agents.emi_reminder.loop import Conversation
from agents.emi_reminder.prompt import build_system_prompt
from agents.emi_reminder.session import CallSession
from agents.emi_reminder.tools import TOOLS
from llm.gemini import GeminiLLM

GREY, BOLD, RESET = "\033[90m", "\033[1m", "\033[0m"


def show_new_tool_calls(conversation: Conversation, seen: int) -> int:
    for event in conversation.transcript[seen:]:
        if event["role"] == "tool":
            print(f"{GREY}   [tool] {event['name']}({json.dumps(event['args'])}) -> {json.dumps(event['result'])}{RESET}")
        elif event["role"] == "error":
            print(f"{GREY}   [error] {event['text']}{RESET}")
    return len(conversation.transcript)


async def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--list" in sys.argv:
        for b in load_borrowers().values():
            print(f"{b.borrower_id}  {b.name:<16} {b.loan_type:<22} {b.status:<9} dob {b.dob}  {b.preferred_language}")
        return

    load_dotenv()
    borrower = get_borrower(args[0] if args else "LF-1003")
    session = CallSession(borrower, link_force_fail=True if "--fail-link" in sys.argv else None)
    llm = GeminiLLM(build_system_prompt(borrower), TOOLS)
    conversation = Conversation(session, llm)

    print(f"{GREY}Calling {borrower.name} ({borrower.borrower_id}). Model: {config.LLM_MODEL}. "
          f"Their date of birth is {borrower.dob}. Type /hangup to hang up.{RESET}\n")

    seen = 0
    started_at = datetime.now()
    reply = await conversation.start()
    seen = show_new_tool_calls(conversation, seen)
    print(f"{BOLD}{config.AGENT_NAME}:{RESET} {reply}")

    try:
        while not conversation.ended:
            text = (await asyncio.to_thread(input, f"{BOLD}You:{RESET} ")).strip()
            if text == "/hangup":
                break
            if not text:
                continue
            reply = await conversation.borrower_says(text)
            seen = show_new_tool_calls(conversation, seen)
            print(f"{BOLD}{config.AGENT_NAME}:{RESET} {reply}")
    except (KeyboardInterrupt, EOFError):
        print()

    await conversation.hang_up()
    log_path = save_call(conversation, started_at=started_at)
    print(f"\n{GREY}Outcome record (added to {config.OUTCOMES_FILE.relative_to(config.ROOT)}):{RESET}")
    print(json.dumps(asdict(session.record), indent=2, ensure_ascii=False))
    print(f"{GREY}Full call log: {log_path.relative_to(config.ROOT)}{RESET}")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (RuntimeError, KeyError) as e:
        sys.exit(f"Error: {e}")
