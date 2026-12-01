# Phase 6: Stretch Goals

Status: Out of scope for the two-day build, except basic Hindi switching (item 1). The rest is listed as "next" in the report.

## Rule

Start only when phases 1 to 5 are solid. The assignment says a narrow agent that sounds great beats a broad one.

## Learn first

| Concept | Why it matters here |
|---|---|
| Multilingual and code-switching STT | Hindi and English in one audio stream |
| Multilingual TTS voices | One voice across both languages |
| Answering machine detection | How systems tell a person from a voicemail |

## Priority order

| # | Stretch goal | Effort | Value | Plan |
|---|---|---|---|---|
| 1 | Hindi and English switching | Medium | High | Needed for a required scenario. Multilingual STT and TTS voice. Hindi spoken numbers in code. |
| 2 | Dashboard of outcomes and eval results | Low | Medium | One static page that reads the results files. |
| 3 | Voicemail and no-answer detection | Low | Medium | Detect a long greeting or a beep. Record `no_response`. Leave no details. |
| 4 | Voice-level evals | High | High | Simulated borrower speaks through TTS into the real pipeline. Tests STT errors and barge-in. |
| 5 | Live hand-off to a human | High | Low | Out of scope unless time remains. The escalate flag covers the requirement. |

## Hindi notes

- A mid-call switch is a required response, so basic Hindi belongs in the core. Smooth code-mixing is the stretch.
- STT must handle both languages in one stream.
- One TTS voice must speak both, or the voice changes mid-call.
- Hindi numbers from 1 to 99 are irregular. Code needs a full table.

## Done when

Each stretch goal has its own eval scenario or demo clip. Anything unfinished is listed in the report as "next".

## Open points

- Q2 deadline decides how far down this list we go.
