"""Did the caller really say this date?

The LLM turns the caller's words into a date, such as 1990-03-05. A small model
sometimes fills in a part the caller never said: it hears "fifth March" and
adds a year. Code closes that hole. It reads the caller's own words, turns
number words and digits into numbers, and checks that the day, the month and
the year of the LLM's date are all there.

    "It's March 5, 1990"            -> 3, 5, 1990        all three parts said
    "fifth March nineteen ninety"   -> 5, 3, 19, 90      all three parts said
    "paanch March unnees sau nabbe" -> 5, 3, 19, 100, 90 all three parts said
    "fifth March"                   -> 5, 3              the year is missing

The check is lenient where it cannot be sure. If the caller clearly spoke a
year in words we cannot read ("unnees sau chhiyasi"), the year counts as said.
A wrong refusal only makes the agent ask again. A wrong acceptance lets a
guessed date through, so the day and month are never assumed.
"""

import re
from collections import Counter
from datetime import date

UNITS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8,
    "ninth": 9, "tenth": 10, "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14,
    "fifteenth": 15, "sixteenth": 16, "seventeenth": 17, "eighteenth": 18, "nineteenth": 19,
}
TENS = {
    "twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80,
    "ninety": 90, "twentieth": 20, "thirtieth": 30,
}
BIG = {"hundred": 100, "thousand": 1000, "sau": 100, "hazaar": 1000, "hazar": 1000,
       "सौ": 100, "हजार": 1000, "हज़ार": 1000}

MONTHS = {
    "january": 1, "jan": 1, "february": 2, "feb": 2, "march": 3, "mar": 3, "april": 4, "apr": 4,
    "may": 5, "june": 6, "jun": 6, "july": 7, "jul": 7, "august": 8, "aug": 8, "september": 9,
    "sept": 9, "sep": 9, "october": 10, "oct": 10, "november": 11, "nov": 11, "december": 12, "dec": 12,
    "जनवरी": 1, "फरवरी": 2, "फ़रवरी": 2, "मार्च": 3, "अप्रैल": 4, "मई": 5, "जून": 6, "जुलाई": 7,
    "अगस्त": 8, "सितंबर": 9, "सितम्बर": 9, "अक्टूबर": 10, "अक्तूबर": 10, "नवंबर": 11, "नवम्बर": 11,
    "दिसंबर": 12, "दिसम्बर": 12,
}

# Hindi numbers, in Roman letters and in Devanagari. Days 1 to 31, and the round tens.
HINDI = {
    "ek": 1, "pehli": 1, "pahli": 1, "teen": 3, "chaar": 4, "paanch": 5,
    "panch": 5, "chhe": 6, "chhah": 6, "cheh": 6, "saat": 7, "aath": 8, "nau": 9,
    "das": 10, "gyarah": 11, "gyaarah": 11, "barah": 12, "baarah": 12, "terah": 13, "chaudah": 14,
    "pandrah": 15, "solah": 16, "satrah": 17, "atharah": 18, "athaarah": 18, "unnees": 19, "unnis": 19,
    "unnish": 19, "bees": 20, "ikkees": 21, "ikkis": 21, "baees": 22, "bais": 22,
    "teis": 23, "tees": 30, "chaubees": 24, "chaubis": 24, "pachees": 25, "pachis": 25,
    "chhabbees": 26, "chhabbis": 26, "sattaees": 27, "sattais": 27, "atthaees": 28, "atthais": 28,
    "untees": 29, "untis": 29, "ikattees": 31, "ikattis": 31, "chalis": 40, "chalees": 40,
    "pachas": 50, "pachaas": 50, "saath": 60, "sattar": 70, "assi": 80, "nabbe": 90,
    "एक": 1, "पहली": 1, "दो": 2, "तीन": 3, "चार": 4, "पाँच": 5, "पांच": 5, "छह": 6, "छः": 6, "छे": 6,
    "सात": 7, "आठ": 8, "नौ": 9, "दस": 10, "ग्यारह": 11, "बारह": 12, "तेरह": 13, "चौदह": 14,
    "पंद्रह": 15, "पन्द्रह": 15, "सोलह": 16, "सत्रह": 17, "अठारह": 18, "उन्नीस": 19, "बीस": 20,
    "इक्कीस": 21, "बाईस": 22, "तेईस": 23, "चौबीस": 24, "पच्चीस": 25, "छब्बीस": 26, "सत्ताईस": 27,
    "अट्ठाईस": 28, "उनतीस": 29, "तीस": 30, "इकतीस": 31, "इकत्तीस": 31, "चालीस": 40, "पचास": 50,
    "साठ": 60, "सत्तर": 70, "अस्सी": 80, "नब्बे": 90,
}

ORDINAL_SUFFIX = re.compile(r"^(\d+)(st|nd|rd|th)$")
# Split on spaces and punctuation. Not on \W: that would cut Hindi words at their vowel signs.
SEPARATORS = re.compile(r"[\s,.;:!?/\\\-–—।\"'()\[\]_]+")


def numbers_said(text: str) -> Counter:
    """Every number and month in the text, as numbers. A month name counts as its number."""
    found: list[int] = []
    last_was_tens = False
    for word in (w for w in SEPARATORS.split(str(text).lower()) if w):
        match = ORDINAL_SUFFIX.match(word)
        if match:
            word = match.group(1)
        tens = False
        if word.isdigit():
            value = int(word)
        elif word in UNITS:
            value = UNITS[word]
            if last_was_tens and 1 <= value <= 9:      # "twenty" "first" -> 21, "eighty" "four" -> 84
                found[-1] += value
                last_was_tens = False
                continue
        elif word in TENS:
            value, tens = TENS[word], True
        elif word in BIG:
            value = BIG[word]
        elif word in MONTHS:
            value = MONTHS[word]
        elif word in HINDI:
            value = HINDI[word]
        else:
            last_was_tens = False
            continue
        found.append(value)
        last_was_tens = tens
    return Counter(found)


def parts_not_said(claimed: date, caller_text: str) -> list[str]:
    """Which parts of the claimed date did the caller never say? An empty list means all were said."""
    said = numbers_said(caller_text)
    missing = []

    if said[claimed.day] < 1:
        missing.append("day")
    # When day and month are the same number, such as the fifth of May, it must be said twice.
    month_needed = 2 if claimed.month == claimed.day else 1
    if said[claimed.month] < month_needed:
        missing.append("month")

    short_year = claimed.year % 100
    short_year_needed = 1 + (short_year == claimed.day) + (short_year == claimed.month)
    year_said = (
        said[claimed.year] >= 1                 # "1990"
        or said[short_year] >= short_year_needed  # "nineteen ninety", "90"
        or said[100] >= 1 or said[1000] >= 1    # "unnees sau ...", "two thousand ...": a year in words
    )
    if not year_said:
        missing.append("year")
    return missing
