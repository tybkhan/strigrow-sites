import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from lead_dedupe import dedupe_leads


class DedupeLeadsTests(unittest.TestCase):
    def test_keeps_first_and_normalizes_phone(self):
        rows = [
            {"name": "A", "phone": "+1 (416) 555-0123"},
            {"name": "A again", "phone": "+14165550123"},
            {"name": "B", "phone": "+44 20 7946 0958"},
        ]
        kept, duplicates, blocked, invalid = dedupe_leads(rows)
        self.assertEqual([row["name"] for row in kept], ["A", "B"])
        self.assertEqual(kept[0]["phone"], "+14165550123")
        self.assertEqual(len(duplicates), 1)
        self.assertEqual(blocked, [])
        self.assertEqual(invalid, [])

    def test_drops_blocklisted_numbers_in_any_format(self):
        rows = [
            {"name": "Stop", "phone": "+14165550123"},
            {"name": "Ok", "phone": "+14165550124"},
        ]
        kept, _, blocked, _ = dedupe_leads(rows, blocked=["+1 416-555-0123"])
        self.assertEqual([row["name"] for row in kept], ["Ok"])
        self.assertEqual([row["name"] for row in blocked], ["Stop"])

    def test_invalid_numbers_are_reported_not_kept(self):
        rows = [
            {"name": "No country code", "phone": "4165550123"},
            {"name": "Empty", "phone": ""},
        ]
        kept, _, _, invalid = dedupe_leads(rows)
        self.assertEqual(kept, [])
        self.assertEqual(len(invalid), 2)


if __name__ == "__main__":
    unittest.main()
