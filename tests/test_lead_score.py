import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))

from lead_score import score_lead


class LeadScoreTests(unittest.TestCase):
    def test_strong_lead_scores_high(self):
        score, tier, _ = score_lead(reviews=84, rating=4.9, team_size=4,
                                    runs_ads=True, textable=True)
        self.assertEqual(score, 95)
        self.assertEqual(tier, "high")

    def test_weak_lead_scores_low(self):
        score, tier, _ = score_lead(reviews=3, rating=4.2, team_size=1)
        self.assertEqual(score, 23)
        self.assertEqual(tier, "low")

    def test_no_signals_scores_zero(self):
        score, tier, reasons = score_lead()
        self.assertEqual((score, tier, reasons), (0, "low", []))

    def test_existing_website_is_skip_even_when_strong(self):
        score, tier, reasons = score_lead(reviews=200, rating=5.0,
                                          team_size=5, runs_ads=True,
                                          textable=True, has_website=True)
        self.assertEqual(score, 100)
        self.assertEqual(tier, "skip")
        self.assertIn("already has a website", reasons)

    def test_medium_band(self):
        score, tier, _ = score_lead(reviews=30, rating=4.6, team_size=3)
        self.assertEqual(score, 54)
        self.assertEqual(tier, "medium")

    def test_large_team_scores_less_than_small_team(self):
        small, _, _ = score_lead(team_size=5)
        large, _, _ = score_lead(team_size=80)
        self.assertGreater(small, large)

    def test_solo_operator_still_earns_points(self):
        score, _, reasons = score_lead(team_size=1)
        self.assertEqual(score, 8)
        self.assertEqual(reasons, ["team +8"])

    def test_missing_rating_and_team_earn_nothing(self):
        score, _, reasons = score_lead(reviews=60)
        self.assertEqual(score, 25)
        self.assertEqual(reasons, ["reviews +25"])

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            score_lead(reviews=-1)
        with self.assertRaises(ValueError):
            score_lead(rating=5.5)
        with self.assertRaises(ValueError):
            score_lead(team_size=-2)


if __name__ == "__main__":
    unittest.main()
