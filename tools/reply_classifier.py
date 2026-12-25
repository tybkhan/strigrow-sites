"""Classify a short outreach reply so opt-outs are never answered.

The dangerous mistake in text outreach is replying to someone who
asked to stop. This sorts a reply into one bucket, in safety order:
opt-out first, then wrong number and not-interested, then interested
and plain questions. Anything it cannot place is "unclear" and goes
to a human instead of being guessed at.

Usage:
    python3 tools/reply_classifier.py "STOP"
    # opt_out (do_not_contact)
    python3 tools/reply_classifier.py "Sure, send it over"
    # interested (reply)
"""

import argparse
import re
import sys

# (category, action, patterns) -- checked in this order, first match wins.
RULES = [
    ("opt_out", "do_not_contact", [
        r"\bstop\b", r"\bunsubscribe\b", r"\bremove me\b",
        r"\btake me off\b", r"\bdo not (text|message|contact)\b",
        r"\bdon'?t (text|message|contact) me\b", r"\bleave me alone\b",
    ]),
    ("wrong_number", "close", [
        r"\bwrong number\b", r"\bnot my number\b",
        r"\bno longer (at|with|works?)\b", r"\bwrong person\b",
    ]),
    ("not_interested", "close", [
        r"\bnot interested\b", r"\bno thanks?\b", r"\bno thank you\b",
        r"\bwe'?re (good|all set|covered)\b", r"\balready have (a|one)\b",
        r"\bnot (right now|at this time)\b", r"\bpass\b",
    ]),
    ("interested", "reply", [
        r"\bhow much\b", r"\bwhat'?s the (price|cost)\b", r"\bsend (it|me|over)\b",
        r"\b(sure|yes|yeah|yep|ok|okay|sounds good)\b",
        r"\btell me more\b", r"\binterested\b", r"\blet'?s (talk|chat)\b",
    ]),
]


def classify(reply):
    """Return (category, action) for one reply message."""
    text = " ".join((reply or "").strip().lower().split())
    if not text:
        return ("unclear", "review_manually")
    for category, action, patterns in RULES:
        if any(re.search(p, text) for p in patterns):
            return (category, action)
    if "?" in text:
        return ("question", "reply")
    return ("unclear", "review_manually")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reply", nargs="+", help="The reply text")
    args = parser.parse_args(argv)
    category, action = classify(" ".join(args.reply))
    print(f"{category} ({action})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
