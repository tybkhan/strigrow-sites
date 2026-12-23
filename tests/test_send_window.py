import os
import sys
import unittest
from datetime import datetime, time, timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from send_window import check, is_inside_window


class WindowTests(unittest.TestCase):
    def test_boundaries(self):
        self.assertFalse(is_inside_window(time(8, 59)))
        self.assertTrue(is_inside_window(time(9, 0)))
        self.assertTrue(is_inside_window(time(19, 59)))
        self.assertFalse(is_inside_window(time(20, 0)))

    def test_custom_window(self):
        # UK-style 10:00-16:00 window.
        self.assertFalse(is_inside_window(time(9, 30), 10, 16))
        self.assertTrue(is_inside_window(time(10, 0), 10, 16))
        self.assertFalse(is_inside_window(time(16, 0), 10, 16))

    def test_end_at_midnight(self):
        self.assertTrue(is_inside_window(time(23, 59), 9, 24))

    def test_invalid_window_rejected(self):
        with self.assertRaises(ValueError):
            is_inside_window(time(12, 0), 20, 9)


class CheckTests(unittest.TestCase):
    def test_converts_instant_to_lead_zone(self):
        # 14:00 UTC in December is 09:00 in Toronto (EST, UTC-5).
        instant = datetime(2026, 12, 23, 14, 0, tzinfo=timezone.utc)
        local, inside = check("America/Toronto", now=instant)
        self.assertEqual(local.hour, 9)
        self.assertTrue(inside)

    def test_night_in_lead_zone_is_outside(self):
        # Same instant is 19:30 in Kolkata but 09:00 in Toronto;
        # 03:00 UTC is 22:00 the previous evening in Toronto.
        instant = datetime(2026, 12, 23, 3, 0, tzinfo=timezone.utc)
        local, inside = check("America/Toronto", now=instant)
        self.assertEqual(local.hour, 22)
        self.assertFalse(inside)

    def test_unknown_zone_rejected(self):
        with self.assertRaises(ValueError):
            check("Not/AZone")

    def test_naive_now_rejected(self):
        with self.assertRaises(ValueError):
            check("Europe/London", now=datetime(2026, 12, 23, 12, 0))


if __name__ == "__main__":
    unittest.main()
