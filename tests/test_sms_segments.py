import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from sms_segments import analyze


class TestSmsSegments(unittest.TestCase):
    def test_short_ascii_is_one_gsm_segment(self):
        info = analyze("Hi, do you cover my area?")
        self.assertEqual(info["encoding"], "GSM-7")
        self.assertEqual(info["units"], 25)
        self.assertEqual(info["segments"], 1)
        self.assertEqual(info["remaining"], 135)
        self.assertEqual(info["non_gsm"], [])

    def test_exactly_160_gsm_chars_is_one_segment(self):
        info = analyze("a" * 160)
        self.assertEqual(info["segments"], 1)
        self.assertEqual(info["remaining"], 0)

    def test_161_gsm_chars_needs_two_concat_segments(self):
        info = analyze("a" * 161)
        self.assertEqual(info["segments"], 2)
        self.assertEqual(info["remaining"], 2 * 153 - 161)

    def test_extension_chars_count_double(self):
        # Euro sign and braces live in the GSM-7 extension table.
        info = analyze("Price: 60€ {ok}")
        self.assertEqual(info["encoding"], "GSM-7")
        self.assertEqual(info["units"], len("Price: 60 ok") + 2 * 3)

    def test_smart_quote_forces_ucs2(self):
        info = analyze("We’re open today")
        self.assertEqual(info["encoding"], "UCS-2")
        self.assertEqual(info["non_gsm"], ["’"])
        self.assertEqual(info["segments"], 1)
        self.assertEqual(info["remaining"], 70 - len("We’re open today"))

    def test_long_ucs2_message_segments_at_67(self):
        info = analyze("’" + "a" * 149)  # 150 units total
        self.assertEqual(info["units"], 150)
        self.assertEqual(info["segments"], 3)
        self.assertEqual(info["remaining"], 3 * 67 - 150)

    def test_emoji_counts_two_units(self):
        info = analyze("Hi 👋")
        self.assertEqual(info["encoding"], "UCS-2")
        self.assertEqual(info["units"], 5)  # H, i, space, surrogate pair

    def test_empty_message_is_one_empty_segment(self):
        info = analyze("")
        self.assertEqual(info["encoding"], "GSM-7")
        self.assertEqual(info["units"], 0)
        self.assertEqual(info["segments"], 1)


if __name__ == "__main__":
    unittest.main()
