"""Turn amounts and dates into words a person would say on a phone call.

Why code does this, and not the LLM or the TTS:
  - The LLM might write "Rs. 12,500" and the TTS might read it badly.
  - Code gives the same natural wording on every call.
The verify tool hands these spoken forms to the LLM, ready to use.

Amounts use the Indian number system: thousand, lakh, crore.
"""

from datetime import date

_ONES = [
    "zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
    "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
    "sixteen", "seventeen", "eighteen", "nineteen",
]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]

_ORDINALS = {
    1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth",
    7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth", 11: "eleventh",
    12: "twelfth", 13: "thirteenth", 14: "fourteenth", 15: "fifteenth",
    16: "sixteenth", 17: "seventeenth", 18: "eighteenth", 19: "nineteenth",
    20: "twentieth", 30: "thirtieth",
}

# Largest unit first. 1 crore = 1,00,00,000 and 1 lakh = 1,00,000.
_UNITS = [(10_000_000, "crore"), (100_000, "lakh"), (1_000, "thousand"), (100, "hundred")]


def _below_hundred(n: int) -> str:
    if n < 20:
        return _ONES[n]
    tens, ones = divmod(n, 10)
    return _TENS[tens] if ones == 0 else f"{_TENS[tens]}-{_ONES[ones]}"


def number_to_words(n: int) -> str:
    """12500 -> 'twelve thousand five hundred'. 125000 -> 'one lakh twenty-five thousand'."""
    if n < 0:
        raise ValueError("Negative numbers are not supported")
    if n < 100:
        return _below_hundred(n)
    parts = []
    for value, name in _UNITS:
        if n >= value:
            count, n = divmod(n, value)
            parts.append(f"{number_to_words(count)} {name}")
    if n:
        parts.append(_below_hundred(n))
    return " ".join(parts)


def spoken_amount(rupees: int) -> str:
    """12500 -> 'twelve thousand five hundred rupees'."""
    unit = "rupee" if rupees == 1 else "rupees"
    return f"{number_to_words(rupees)} {unit}"


def spoken_digits(digits: str) -> str:
    """'4821' -> 'four eight two one'. For phone number endings."""
    return " ".join(_ONES[int(ch)] for ch in digits)


def ordinal(day: int) -> str:
    """5 -> 'fifth'. 21 -> 'twenty-first'."""
    if day in _ORDINALS:
        return _ORDINALS[day]
    tens, ones = divmod(day, 10)
    return f"{_TENS[tens]}-{_ORDINALS[ones]}"


def spoken_date_hinglish(d: date) -> str:
    """date(2026, 11, 29) -> 'twenty-nine November'.

    In a Hindi sentence people say "twenty-nine November ko", not
    "the twenty-ninth of November ko".
    """
    return f"{number_to_words(d.day)} {d.strftime('%B')}"


def spoken_date(d: date, today: date | None = None, with_weekday: bool = False) -> str:
    """date(2026, 12, 5) -> 'the fifth of December'.

    with_weekday=True -> 'Saturday, the fifth of December'.
    The year is spoken only when it differs from today's year.
    """
    text = f"the {ordinal(d.day)} of {d.strftime('%B')}"
    if with_weekday:
        text = f"{d.strftime('%A')}, {text}"
    if today is not None and d.year != today.year:
        text += f" {number_to_words(d.year // 100)} {number_to_words(d.year % 100)}"
    return text
