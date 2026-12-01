"""Which language is the caller speaking right now?

The prompt tells the agent to follow the caller's language. A small model does
not hold that rule well, so code helps: it works out the language of each caller
turn and attaches a one-line hint to that turn. The hint sits next to the words
the model is about to answer, which is where a small model pays attention.
Every caller turn carries the hint, in both languages, so code alone owns the
language and the model never has to guess it.

Detection, in order:
    1. Devanagari letters in the text      -> Hindi. Certain. Deepgram writes Hindi this way.
    2. Common Hindi words in Roman letters -> Hindi. For text chat, evals, and STTs that write Roman.
    3. Three or more words, none Hindi      -> English. A turn of only numbers and month
       names decides nothing: a Hindi speaker also says a date as "five March nineteen ninety".
    4. A short reply ("yes", "ok", "March")  -> no decision. Keep the current language.
"""

import re

from agents.emi_reminder.spoken_date import BIG, MONTHS, TENS, UNITS

# Words that say nothing about the language: both Hindi and English speakers use them for dates.
NEUTRAL_WORDS = set(UNITS) | set(TENS) | set(BIG) | set(MONTHS)

DEVANAGARI = re.compile(r"[ऀ-ॿ]")

# Everyday Hindi words that are not also English words.
ROMAN_HINDI_WORDS = {
    "haan", "han", "nahi", "nahin", "nahi", "kya", "kyun", "kyon", "kyu", "hai", "hain", "hoon", "hun",
    "mujhe", "mera", "meri", "mere", "main", "aap", "aapka", "aapki", "tum", "kaun", "kaise", "kab",
    "kahan", "kitna", "kitni", "abhi", "kal", "aaj", "parso", "theek", "thik", "accha", "achha", "acha",
    "ji", "bhai", "paisa", "paise", "kar", "karna", "karunga", "karungi", "dunga", "dungi", "de", "dena",
    "chahiye", "sakta", "sakti", "raha", "rahi", "tha", "thi", "ho", "gaya", "gayi", "bol", "bolo",
    "batao", "bataiye", "samay", "waqt", "baad", "pehle", "lekin", "aur", "bhi", "toh", "matlab",
    "namaste", "dhanyavaad", "shukriya", "bilkul", "zaroor", "tarikh", "tareekh", "mahina",
    "bhej", "bhejo", "dijiye", "kijiye", "karo", "wala", "wali", "isliye", "kyunki", "sahi", "galat",
    # Number words, because a date of birth in Hindi is mostly numbers.
    "ek", "teen", "chaar", "paanch", "panch", "chhe", "chhah", "saat", "aath", "nau", "das", "gyarah",
    "barah", "bees", "tees", "chalis", "pachas", "saath", "sattar", "assi", "nabbe", "sau", "hazaar",
    "hazar", "unnees", "unnis", "ikkis", "pachees", "pehli", "doosri", "teesri",
}
ROMAN_HINDI_WORDS.discard("teen")      # also an English word

# A move to English needs clear evidence, so one English-looking phrase does not flip a Hindi caller.
MIN_WORDS_FOR_ENGLISH = 3

HINTS = {
    "hi": "[The caller is speaking Hindi. Write this whole reply in everyday spoken Hindi. Only amounts, dates and words such as EMI, loan and payment link stay in English.]",
    "en": "[The caller is speaking English. Answer in English.]",
}
# In a voice call the text is read aloud, and a voice reads Hindi best in its own script.
HINT_HINDI_DEVANAGARI = HINTS["hi"][:-1] + " Write the Hindi words in Devanagari script.]"


def hint_for(language: str, hindi_script: str = "roman") -> str:
    if language == "hi" and hindi_script == "devanagari":
        return HINT_HINDI_DEVANAGARI
    return HINTS.get(language, HINTS["en"])


def detect_language(text: str) -> str | None:
    """Return "hi", "en", or None when the turn is too short to tell."""
    if DEVANAGARI.search(text):
        return "hi"
    words = [w for w in re.split(r"[\W_]+", text.lower()) if w]
    hindi = sum(1 for w in words if w in ROMAN_HINDI_WORDS)
    if hindi >= 2 or (hindi == 1 and len(words) <= 3):
        return "hi"
    # A turn of only numbers and month names decides nothing. One plain English word next to
    # them does: "Maybe fourth of December" is English, "Five March nineteen ninety" is unknown.
    english = [w for w in words if w not in NEUTRAL_WORDS and not w.isdigit()]
    if len(words) >= MIN_WORDS_FOR_ENGLISH and hindi == 0 and english:
        return "en"
    return None
