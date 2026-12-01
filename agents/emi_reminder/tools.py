"""The three tools, as the LLM sees them.

Each description is a small prompt. The LLM reads it to decide WHEN to call
the tool and WHAT to send. The code that runs each tool is in session.py.

The tools are written once here, in a neutral shape:
    name, description, properties (JSON Schema), required
The text loop and the voice layer each convert this shape to what their
library expects. One source means the two modes cannot drift apart.
"""

from .outcome import LLM_OUTCOMES

TOOLS = [
    {
        "name": "verify_identity",
        "description": (
            "Check the caller's date of birth against our records. Call this as soon as the "
            "caller states a date of birth. Loan details are returned only when the status is "
            "'verified'. Follow the instruction in the result for any other status."
        ),
        "properties": {
            "date_of_birth": {
                "type": "string",
                "description": (
                    "The date of birth the caller said, as YYYY-MM-DD. "
                    "Example: 'twelfth August nineteen eighty-one' is 1981-08-12. "
                    "If the day, month or year is missing, ask the caller instead of guessing."
                ),
            },
        },
        "required": ["date_of_birth"],
    },
    {
        "name": "send_payment_link",
        "description": (
            "Send the payment link by SMS to the borrower's registered mobile number. Call this "
            "only after the caller agrees to receive it. It takes a few seconds. The system "
            "already knows the number and the amount."
        ),
        "properties": {},
        "required": [],
    },
    {
        "name": "end_call",
        "description": (
            "Record the result of the call. Call this once, when the outcome is clear and before "
            "you say goodbye. If the status is 'rejected', fix the problem with the caller and "
            "call it again. If the status is 'saved', say a one-sentence goodbye."
        ),
        "properties": {
            "outcome": {
                "type": "string",
                "enum": list(LLM_OUTCOMES),
                "description": (
                    "will_pay: will pay by the due date, or right away if overdue. "
                    "already_paid: says the payment is already made. "
                    "promise_to_pay: commits to a specific later date. "
                    "hardship: cannot pay because of financial difficulty. "
                    "dispute: disputes the amount, a fee, or says the loan is not theirs. "
                    "wrong_number: this is not the borrower's number. "
                    "third_party: someone else answered, such as a family member. "
                    "callback_requested: asked to be called at another time. "
                    "stop_requested: asked to end the call or to stop calling. "
                    "verification_failed: identity could not be verified. "
                    "no_response: the caller stayed silent."
                ),
            },
            "promise_to_pay_date": {
                "type": "string",
                "description": (
                    "Needed for promise_to_pay only. The date the caller committed to, as "
                    "YYYY-MM-DD. Work it out from today's date, and confirm it with the caller first."
                ),
            },
            "callback_time": {
                "type": "string",
                "description": "When the caller wants a call back, in their words. Example: 'tomorrow after 6 pm'.",
            },
            "escalate_to_human": {
                "type": "boolean",
                "description": (
                    "True if a human should follow up: hardship, a dispute, or the caller asked "
                    "for a person."
                ),
            },
            "payment_link_offered": {
                "type": "boolean",
                "description": (
                    "True if you offered the payment link on this call, or the caller said they do "
                    "not want one. Needed for will_pay and promise_to_pay."
                ),
            },
            "notes": {
                "type": "string",
                "description": "One short sentence with anything useful for the team. No private details.",
            },
        },
        "required": ["outcome"],
    },
]

TOOL_NAMES = [tool["name"] for tool in TOOLS]
