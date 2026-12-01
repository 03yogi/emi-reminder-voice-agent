"""Run with:  python3 -m unittest discover -s tests -v"""

import unittest
from datetime import date

from agents.emi_reminder.speech import number_to_words, ordinal, spoken_amount, spoken_date, spoken_date_hinglish


class TestAmounts(unittest.TestCase):
    def test_assignment_example(self):
        self.assertEqual(spoken_amount(12500), "twelve thousand five hundred rupees")

    def test_every_borrower_amount(self):
        cases = {
            8400: "eight thousand four hundred rupees",
            32750: "thirty-two thousand seven hundred fifty rupees",
            6200: "six thousand two hundred rupees",
            18900: "eighteen thousand nine hundred rupees",
            9750: "nine thousand seven hundred fifty rupees",
            125000: "one lakh twenty-five thousand rupees",
            4350: "four thousand three hundred fifty rupees",
            350: "three hundred fifty rupees",
            6550: "six thousand five hundred fifty rupees",
            125750: "one lakh twenty-five thousand seven hundred fifty rupees",
        }
        for amount, expected in cases.items():
            self.assertEqual(spoken_amount(amount), expected)

    def test_small_and_edge_numbers(self):
        self.assertEqual(number_to_words(0), "zero")
        self.assertEqual(number_to_words(19), "nineteen")
        self.assertEqual(number_to_words(40), "forty")
        self.assertEqual(number_to_words(99), "ninety-nine")
        self.assertEqual(number_to_words(100), "one hundred")
        self.assertEqual(number_to_words(1005), "one thousand five")
        self.assertEqual(spoken_amount(1), "one rupee")

    def test_indian_units(self):
        self.assertEqual(number_to_words(100000), "one lakh")
        self.assertEqual(number_to_words(2500000), "twenty-five lakh")
        self.assertEqual(number_to_words(10000000), "one crore")

    def test_negative_is_rejected(self):
        with self.assertRaises(ValueError):
            number_to_words(-5)


class TestDates(unittest.TestCase):
    def test_ordinals(self):
        self.assertEqual(ordinal(1), "first")
        self.assertEqual(ordinal(5), "fifth")
        self.assertEqual(ordinal(12), "twelfth")
        self.assertEqual(ordinal(20), "twentieth")
        self.assertEqual(ordinal(21), "twenty-first")
        self.assertEqual(ordinal(30), "thirtieth")
        self.assertEqual(ordinal(31), "thirty-first")

    def test_plain_date(self):
        self.assertEqual(spoken_date(date(2026, 12, 5)), "the fifth of December")

    def test_short_form_for_a_hindi_sentence(self):
        self.assertEqual(spoken_date_hinglish(date(2026, 11, 29)), "twenty-nine November")
        self.assertEqual(spoken_date_hinglish(date(2026, 12, 4)), "four December")

    def test_date_with_weekday(self):
        self.assertEqual(
            spoken_date(date(2026, 12, 4), with_weekday=True),
            "Friday, the fourth of December",
        )

    def test_year_spoken_only_when_different(self):
        today = date(2026, 11, 29)
        self.assertEqual(spoken_date(date(2026, 12, 31), today=today), "the thirty-first of December")
        self.assertEqual(
            spoken_date(date(2027, 1, 3), today=today),
            "the third of January twenty twenty-seven",
        )


if __name__ == "__main__":
    unittest.main()
