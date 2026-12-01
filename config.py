"""All tunable settings in one place.

Change a value here, restart, and the behaviour changes.
Safety rules (the verification gate, forced escalation, record checks)
are NOT settings. They live in code so a setting cannot switch them off.
"""

import os
from pathlib import Path

# --- Identity ---------------------------------------------------------------
AGENT_NAME = "Asha"
LENDER_NAME = "Lumen Finance"

# --- LLM --------------------------------------------------------------------
# Set LLM_MODEL in the environment to try another model without editing this file:
#     LLM_MODEL=gemini-3.6-flash .venv/bin/python chat.py
# Measured on 2026-11-29, free tier: gemini-3.6-flash allows 5 requests per
# minute, which is too few for one call. gemini-3.5-flash-lite had no such
# problem and answered in about 1 to 2 seconds per turn.
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash-lite")
LLM_THINKING_LEVEL = "minimal"   # lowest reasoning effort, for a fast first token

# The free tier allows only a few requests per minute. When Gemini answers
# "rate limit", text mode waits and tries again instead of failing the call.
LLM_RATE_LIMIT_WAITS = 3         # how many times to wait for the limit to clear
LLM_RATE_LIMIT_MAX_WAIT = 65     # seconds. Longest single wait.

# --- Call limits ------------------------------------------------------------
MAX_AGENT_TURNS = 25           # forced polite close after this many agent turns
MAX_TOOL_ROUNDS_PER_TURN = 3   # stops the LLM looping on tools without speaking
LLM_RETRIES = 1                # retries when the LLM vendor errors

# When the caller hangs up before an outcome is recorded, give the LLM one
# silent turn to record it. Contact centres call this after-call work.
WRAP_UP_ON_HANGUP = True

# --- Verification -----------------------------------------------------------
# Code checks the date the LLM sends against the caller's own words, so the LLM
# cannot fill in a day, month or year that the caller never said.
REQUIRE_SPOKEN_DATE = True
# Code works out the caller's language on each turn and attaches a one-line hint for the LLM.
LANGUAGE_HINTS = os.getenv("LANGUAGE_HINTS", "on") == "on"
SPOKEN_DATE_FREE_RETRIES = 2   # refusals allowed before each one counts as a wrong attempt
MAX_VERIFY_ATTEMPTS = int(os.getenv("MAX_VERIFY_ATTEMPTS", "4"))   # wrong dates of birth allowed before locking

# --- Payment link (mock tool) -----------------------------------------------
PAYMENT_LINK_DELAY_SECONDS = (2.0, 3.0)  # (min, max). Slow on purpose, to test fillers.
PAYMENT_LINK_FORCE_FAIL = False          # True makes the tool fail, to test recovery

# --- Voice layer ------------------------------------------------------------
# Vendors. To switch, change the name here and add that vendor's key to .env.
STT_VENDOR = os.getenv("STT_VENDOR", "deepgram")
TTS_VENDOR = os.getenv("TTS_VENDOR", "elevenlabs")   # or "sarvam"

STT_MODEL = "nova-3-general"     # Deepgram
STT_LANGUAGE = "multi"           # Hindi and English in one stream

# Model and voice for each TTS vendor. The agent is named Asha, so both voices are female.
# ElevenLabs: the voice is a voice ID. Copy one from "Voices" on elevenlabs.io.
#   The free plan can use the default voices through the API, not Voice Library voices.
# Sarvam: the voice is a speaker name. "bulbul:v4-flash" is its faster model.
TTS_MODELS = {"elevenlabs": "eleven_flash_v2_5", "sarvam": "bulbul:v3"}
# ElevenLabs voices tried so far (all in this account, checked 2026-11-29):
#   MqfpjO5VykPCEsDIFkO4  Tara - Polite Banking Support Agent. Hindi, female. Current choice.
#   ZUrEGyu8GFMwnHbvLhv2  Monika Sogam - Friendly Customer Care. Indian English, female.
#   gHu9GtaHOXcSqFTK06ux  Anjali - Warm, Cheerful and Clear. Hindi, female.
#   EXAVITQu4vr4xnSDxMaL  Sarah. American English, female. A default voice.
TTS_VOICES = {"elevenlabs": "MqfpjO5VykPCEsDIFkO4", "sarvam": "priya"}
TTS_MODEL = os.getenv("TTS_MODEL", TTS_MODELS[TTS_VENDOR])
TTS_VOICE = os.getenv("TTS_VOICE", TTS_VOICES[TTS_VENDOR])
TTS_SPEED = 1.0                                   # speaking speed. 1.0 is normal.

# Text-to-speech reads Hindi best in Devanagari. "roman" keeps it in Latin letters.
HINDI_SCRIPT_IN_VOICE = "devanagari"

# Turn-taking
VAD_CONFIDENCE = 0.7             # how sure the VAD must be that it hears speech
VAD_START_SECONDS = 0.2          # speech must last this long to count. Raise it if noise interrupts the agent.
VAD_STOP_SECONDS = 0.2           # silence before the turn detector is asked
# "smart" = Smart Turn model. "timer" = plain silence timer.
# To compare by ear:  ENDPOINTING_MODE=timer .venv/bin/python bot.py
ENDPOINTING_MODE = os.getenv("ENDPOINTING_MODE", "smart")
ENDPOINT_SILENCE_SECONDS = float(os.getenv("ENDPOINT_SILENCE_SECONDS", "0.7"))   # used only in "timer" mode
# 0 = any sound interrupts. 1 = needs one recognised word, so noise cannot interrupt.
# 2 or 3 also ignores "haan", "okay".
BARGE_IN_MIN_WORDS = int(os.getenv("BARGE_IN_MIN_WORDS", "0"))

# Silence
# First voice call, 2026-11-29: at 6 seconds Asha asked "can you hear me?" while the
# caller was still recalling a date of birth. Raised to 10.
SILENCE_PROMPT_SECONDS = 10      # quiet for this long, then the agent checks in
SILENCE_PROMPTS_BEFORE_CLOSE = 1 # check-ins before the agent closes the call
END_CALL_HANGUP_SECONDS = 15        # after end_call, if the LLM says no goodbye, code says it and hangs up

# Spoken by code the moment a tool starts, so the caller hears a voice at once.
# A tool turn calls the LLM twice or more, at about 0.8 seconds each. Measured on the
# first voice call: 2.3 to 3.1 seconds of silence on tool turns without a filler.
FILLER_LINES = {
    "verify_identity": {"en": "One moment please.", "hi": "एक moment please."},
    "send_payment_link": {"en": "One moment, I am sending the payment link now.", "hi": "एक moment, मैं payment link अभी भेज रही हूँ।"},
}

DEFAULT_BORROWER_ID = "LF-1003"  # who the voice bot calls. Override with BORROWER_ID.

# --- Evals ------------------------------------------------------------------
EVAL_RUNS_PER_SCENARIO = 3       # conversations vary, so one run proves little
EVAL_CONCURRENCY = 2             # calls running at the same time. Kept low for the free tier.
EVAL_MAX_BORROWER_TURNS = 20     # stops a simulated borrower who never hangs up
EVAL_BORROWER_MODEL = os.getenv("EVAL_BORROWER_MODEL", "gemini-3.5-flash-lite")
# The judge should not be the same model as the agent, so it does not share
# the agent's blind spots.
EVAL_JUDGE_MODEL = os.getenv("EVAL_JUDGE_MODEL", "gemini-3.6-flash")
LONG_TURN_WORDS = 35             # an agent line longer than this is too long for a phone call

# --- Files ------------------------------------------------------------------
ROOT = Path(__file__).parent
BORROWERS_FILE = ROOT / "data" / "borrowers.json"
PROMPT_FILE = Path(os.getenv("PROMPT_FILE", ROOT / "prompts" / "emi_reminder_system_prompt.md"))
OUTCOMES_FILE = ROOT / "outcomes" / "outcomes.jsonl"   # one line per call: the outcome record
CALLS_DIR = ROOT / "calls"                              # one file per call: the full transcript
SCENARIOS_FILE = ROOT / "evals" / "scenarios.yaml"
EVAL_RESULTS_DIR = ROOT / "evals" / "results"
