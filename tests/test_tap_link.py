import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from tap_link import build_tap_link, normalize_phone


class NormalizePhoneTests(unittest.TestCase):
    def test_strips_formatting(self):
        self.assertEqual(normalize_phone("+1 (416) 555-0123"), "+14165550123")

    def test_converts_00_prefix(self):
        self.assertEqual(normalize_phone("0044 20 7946 0958"), "+442079460958")

    def test_rejects_missing_country_code(self):
        with self.assertRaises(ValueError):
            normalize_phone("4165550123")

    def test_rejects_letters(self):
        with self.assertRaises(ValueError):
            normalize_phone("+1-416-CALL-NOW")


class BuildTapLinkTests(unittest.TestCase):
    def test_builds_encoded_link(self):
        link = build_tap_link("+14165550123", "Hi, do you cover my area?")
        self.assertEqual(
            link, "sms:+14165550123?&body=Hi%2C%20do%20you%20cover%20my%20area%3F"
        )

    def test_rejects_empty_message(self):
        with self.assertRaises(ValueError):
            build_tap_link("+14165550123", "   ")


if __name__ == "__main__":
    unittest.main()
