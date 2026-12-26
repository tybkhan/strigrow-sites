import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from follow_up import add_business_days, next_follow_up


class FollowUpTests(unittest.TestCase):
    def test_opt_out_never_followed_up(self):
        self.assertIsNone(next_follow_up(date(2026, 12, 24), "opt_out"))

    def test_wrong_number_and_not_interested_never(self):
        self.assertIsNone(next_follow_up(date(2026, 12, 24), "wrong_number"))
        self.assertIsNone(next_follow_up(date(2026, 12, 24), "not_interested"))

    def test_interested_next_business_day(self):
        # Thu 2026-12-24 -> Fri 2026-12-25
        self.assertEqual(
            next_follow_up(date(2026, 12, 24), "interested"), date(2026, 12, 25)
        )

    def test_no_reply_waits_three_business_days_over_weekend(self):
        # Thu 2026-12-24 + 3 business days = Tue 2026-12-29
        self.assertEqual(
            next_follow_up(date(2026, 12, 24), "no_reply"), date(2026, 12, 29)
        )

    def test_friday_plus_one_skips_weekend(self):
        # Fri 2026-12-25 + 1 business day = Mon 2026-12-28
        self.assertEqual(add_business_days(date(2026, 12, 25), 1), date(2026, 12, 28))

    def test_zero_business_days_is_same_day(self):
        self.assertEqual(add_business_days(date(2026, 12, 26), 0), date(2026, 12, 26))

    def test_unknown_category_rejected(self):
        with self.assertRaises(ValueError):
            next_follow_up(date(2026, 12, 24), "maybe")

    def test_negative_days_rejected(self):
        with self.assertRaises(ValueError):
            add_business_days(date(2026, 12, 24), -1)

    def test_category_case_and_space_tolerated(self):
        self.assertIsNone(next_follow_up(date(2026, 12, 24), " Opt_Out "))


if __name__ == "__main__":
    unittest.main()
