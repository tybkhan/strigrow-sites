"""Work out when (or whether) to follow up an outreach thread.

Two mistakes this prevents: chasing someone who opted out, and
sending a follow-up on a weekend when a small business is closed.
Opt-out, wrong-number and not-interested replies never get a
follow-up date. Everything else is pushed to the next business day.

Usage:
    python3 tools/follow_up.py 2026-12-24 no_reply
    # 2026-12-29 (3 business days later)
    python3 tools/follow_up.py 2026-12-24 opt_out
    # never (do not contact)
"""

import argparse
import sys
from datetime import date, timedelta

# Business days to wait, by reply category (see reply_classifier.py).
WAIT_BUSINESS_DAYS = {
    "interested": 1,
    "question": 1,
    "unclear": 1,
    "no_reply": 3,
}

NEVER = {"opt_out", "wrong_number", "not_interested"}


def add_business_days(start, days):
    """Return the date `days` business days after `start`."""
    if days < 0:
        raise ValueError("days must not be negative")
    current = start
    remaining = days
    while remaining:
        current += timedelta(days=1)
        if current.weekday() < 5:  # Mon-Fri
            remaining -= 1
    return current


def next_follow_up(last_contact, category):
    """Return the follow-up date, or None if never follow up."""
    category = (category or "").strip().lower()
    if category in NEVER:
        return None
    if category not in WAIT_BUSINESS_DAYS:
        raise ValueError(f"unknown category: {category!r}")
    return add_business_days(last_contact, WAIT_BUSINESS_DAYS[category])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("last_contact", help="Last contact date, YYYY-MM-DD")
    parser.add_argument("category", help="Reply category, e.g. no_reply")
    args = parser.parse_args(argv)
    try:
        start = date.fromisoformat(args.last_contact)
        result = next_follow_up(start, args.category)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if result is None:
        print("never (do not contact)")
    else:
        wait = WAIT_BUSINESS_DAYS[args.category.strip().lower()]
        print(f"{result.isoformat()} ({wait} business day(s) later)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
