# Phase 1: Mock Data and Tools

Status: Done. Built and covered by unit tests. Last updated: 2026-11-29.

## Goal

Create the data and tools the agent calls. No LLM and no API key needed.

## Learn first

| Concept | Why it matters here |
|---|---|
| Tool calling (lesson 9, done) | How an LLM asks code to act, and how the result returns |
| Structured output and validation (lesson 12) | Why code, not the LLM, owns the outcome record |
| Text normalisation for TTS | Why digits and dates become words before speech |
| Trust boundary (lesson 11) | Which facts the LLM may hold, and when |

## Files

| File | Holds |
|---|---|
| `data/borrowers.json` | Eight mock borrowers |
| `agents/emi_reminder/borrowers.py` | Loads a borrower. Derives due date and days overdue. |
| `agents/emi_reminder/speech.py` | Turns amounts and dates into spoken words |
| `agents/emi_reminder/session.py` | One call's state: verified, attempts, link sent. Runs the three tools. |
| `agents/emi_reminder/outcome.py` | The outcome record and its rules |
| `agents/emi_reminder/tools.py` | The three tool descriptions the LLM reads |
| `config.py` | Settings: attempts, link delay, forced link failure |
| `tests/` | Unit tests for all of the above |

## Borrower dataset

| Field | Example | Note |
|---|---|---|
| `borrower_id` | `LF-1003` | |
| `name` | `Rahul Sharma` | |
| `dob` | `1990-03-05` | Verification factor |
| `phone_last4` | `4821` | Said when confirming where the link goes |
| `loan_type` | `two-wheeler loan` | |
| `emi_amount` | `12500` | Rupees |
| `due_offset_days` | `-4` | Days from today. Negative means overdue. |
| `late_fee` | `350` | Zero when not overdue |
| `preferred_language` | `en` or `hi` | |

Due date and days overdue are derived from `due_offset_days` at load time. The demo data stays current on any day we run it.

Coverage: upcoming, due today, and overdue. English and Hindi. Overdue borrowers carry a late fee, to support the dispute scenario.

## Tool 1: `verify_identity`

Checks the date of birth and releases the loan details.

| | Detail |
|---|---|
| LLM sends | `date_of_birth` as `YYYY-MM-DD` |
| Code does | Compares with the record. Counts attempts. |

| Case | Result to the LLM |
|---|---|
| Match | `verified`, plus loan details as spoken words |
| No match, first time | `not_matched`, one attempt left |
| No match, second time | `locked`. Close the call politely. |
| Unreadable date | `invalid`. Ask again. Not counted as an attempt. |
| Called after locking | `locked`. Refused. |

Loan details released on a match: loan type, status (`upcoming`, `due_today`, `overdue`), EMI amount, due date, days until due, days overdue, late fee, total due. Amounts and dates arrive as spoken words. The due date also arrives in a short form for Hindi sentences, such as "four December".

Results other than `verified` carry a short instruction for the LLM, such as "Do not say what was wrong. Ask once more for the full date of birth."

The LLM never sees the correct date of birth. It cannot hint at it or confirm part of it.

## Tool 2: `send_payment_link`

Sends the mock payment link by SMS.

| | Detail |
|---|---|
| LLM sends | Nothing. Code knows the borrower and the amount. |
| Code does | Checks the caller is verified. Waits 2 to 3 seconds. Sends the mock link. |

| Case | Result to the LLM |
|---|---|
| Sent | `sent`, to the number ending in the registered last 4 digits |
| Not verified | `refused` |
| Service failed | `failed`. Apologise. The team will send it. No retry. |
| Already sent | `already_sent` |

The delay is deliberate. It lets us prove there is no dead air during a tool call. A test switch makes the tool fail, so we can test recovery.

## Tool 3: `end_call`

Saves the outcome record and ends the call.

| | Detail |
|---|---|
| LLM sends | `outcome`, `promise_to_pay_date`, `callback_time`, `escalate_to_human`, `payment_link_offered`, `notes` |
| Code does | Validates, corrects, appends to `outcomes/outcomes.jsonl`, then hangs up |

| Field | Decided by | Why |
|---|---|---|
| `borrower_id` | Code | Code knows who was called |
| `verified` | Code | From the gate, never from the LLM |
| `payment_link_sent` | Code | True only if the tool sent it |
| `outcome` | LLM, from a fixed list | Needs understanding of the conversation |
| `promise_to_pay_date` | LLM, checked by code | Must be a real date, not in the past |
| `callback_time` | LLM, filtered by code | Free text, such as "tomorrow after 6 pm". Kept only for callback, third-party, hardship and dispute outcomes. |
| `escalate_to_human` | LLM. Code forces it on for hardship and dispute. | The rule must not depend on the model |
| `notes` | LLM | One short sentence |

| Problem | Result to the LLM |
|---|---|
| `promise_to_pay` with no date | Ask the caller for a specific date |
| Date in the past | Confirm the date with the caller |
| `will_pay`, `already_paid` or `promise_to_pay` with an unverified caller | This outcome needs a verified caller |
| `verification_failed` with a verified caller | Choose the outcome that matches the call |
| `will_pay` or `promise_to_pay`, and the link was neither offered nor tried | Offer the payment link first |

The last row is the checklist rule. `payment_link_offered` is not stored in the record. It exists so the agent must state that it offered the link. It was added after the evals showed the offer skipped 5 times in 5. The rule is skipped when the caller has already hung up.

Order at the end of a call:

1. The LLM calls `end_call`. It is instant and silent.
2. Code accepts the record.
3. The agent says goodbye.
4. Code hangs up after the goodbye audio finishes.

Saving comes before the goodbye. If the record is rejected, the call is still open and the agent can ask the missing question.

If the caller hangs up early, the loop gives the LLM one silent wrap-up turn to record the outcome. The note then ends with "[Recorded after the caller hung up.]". If nothing is clear, code saves a record with outcome `incomplete`. Every call produces a record.

## Outcome record

```json
{
  "borrower_id": "LF-1003",
  "verified": true,
  "outcome": "promise_to_pay",
  "promise_to_pay_date": "2026-12-10",
  "callback_time": null,
  "payment_link_sent": true,
  "escalate_to_human": false,
  "notes": "Salary is late this month."
}
```

Outcome values: `will_pay`, `already_paid`, `promise_to_pay`, `hardship`, `dispute`, `wrong_number`, `third_party`, `callback_requested`, `stop_requested`, `verification_failed`, `no_response`, `incomplete`.

`callback_time` is one field beyond the assignment's example record. The assignment gives its record as an example, so the addition is allowed.

## Spoken forms

| Input | Output |
|---|---|
| `12500` | twelve thousand five hundred rupees |
| `125000` | one lakh twenty-five thousand rupees |
| `2026-12-05` | the fifth of December |
| `2026-12-04`, with weekday | Friday, the fourth of December |
| `2026-11-29`, for a Hindi sentence | twenty-nine November |
| `4821` | four eight two one |

Amounts use the Indian number system: thousand, lakh, crore.

## Done when

- Unit tests pass for spoken forms, the verification gate, and every outcome rule.
- A second failed verification locks the session.
- The payment link tool refuses an unverified caller.
- A dropped call still writes a record.
