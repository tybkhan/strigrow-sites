"""Score a local-business lead by signs it can actually pay.

A business with no website is not automatically a good lead: a brand
new one-person shop with two reviews rarely has a monthly budget.
This scores the signals that suggest real money coming in — review
volume, rating, a small team, ads already running, and a textable
number — and explains every point, so a lead list can be worked
best-first instead of top-to-bottom. A lead that already has a
website is marked skip for a no-website offer, however strong it is.

Usage:
    python3 tools/lead_score.py --reviews 84 --rating 4.9 --team 4 --ads --textable
    # 95/100 high (reviews +25, rating +20, team +20, ads +20, textable +10)
    python3 tools/lead_score.py --reviews 3 --rating 4.2 --team 1
    # 23/100 low (reviews +5, rating +10, team +8)
"""

import argparse
import sys


def _band(value, bands):
    """Return points for the first (minimum, points) band value reaches."""
    for minimum, points in bands:
        if value >= minimum:
            return points
    return 0


def score_lead(reviews=0, rating=None, team_size=None, runs_ads=False,
               textable=False, has_website=False):
    """Return (score, tier, reasons) for one lead.

    Score is 0-100. Tier is high (>=70), medium (>=45), low, or skip
    when the business already has a website.
    """
    if reviews < 0:
        raise ValueError("reviews must not be negative")
    if rating is not None and not 0 <= rating <= 5:
        raise ValueError("rating must be between 0 and 5")
    if team_size is not None and team_size < 0:
        raise ValueError("team_size must not be negative")

    parts = [
        ("reviews", _band(reviews, [(100, 30), (50, 25), (20, 18),
                                     (10, 12), (1, 5)])),
        ("rating", 0 if rating is None else
         _band(rating, [(4.8, 20), (4.5, 16), (4.0, 10), (3.5, 4)])),
        ("team", 0 if not team_size else
         20 if 2 <= team_size <= 10 else
         12 if team_size <= 25 else 5),
        ("ads", 20 if runs_ads else 0),
        ("textable", 10 if textable else 0),
    ]
    # A solo operator still earns something; the band above gives a
    # team of 1 the 2-10 points, so correct that here.
    if team_size == 1:
        parts[2] = ("team", 8)

    score = sum(points for _, points in parts)
    reasons = [f"{name} +{points}" for name, points in parts if points]
    if has_website:
        return score, "skip", reasons + ["already has a website"]
    tier = "high" if score >= 70 else "medium" if score >= 45 else "low"
    return score, tier, reasons


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews", type=int, default=0)
    parser.add_argument("--rating", type=float)
    parser.add_argument("--team", type=int)
    parser.add_argument("--ads", action="store_true",
                        help="business already runs ads")
    parser.add_argument("--textable", action="store_true",
                        help="number can receive texts/iMessage")
    parser.add_argument("--has-website", action="store_true")
    args = parser.parse_args(argv)
    try:
        score, tier, reasons = score_lead(
            reviews=args.reviews, rating=args.rating, team_size=args.team,
            runs_ads=args.ads, textable=args.textable,
            has_website=args.has_website)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    detail = ", ".join(reasons) if reasons else "no positive signals"
    print(f"{score}/100 {tier} ({detail})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
