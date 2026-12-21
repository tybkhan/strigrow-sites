"""Build tappable sms: links with a prefilled message body.

Usage:
    python3 tools/tap_link.py +14165550123 "Hi, do you cover my area?"
"""

import re
import sys
from urllib.parse import quote

_PHONE_RE = re.compile(r"^\+[1-9]\d{7,14}$")


def normalize_phone(raw: str) -> str:
    """Strip formatting and return an E.164-style number, or raise."""
    cleaned = re.sub(r"[\s\-().]", "", raw.strip())
    if cleaned.startswith("00"):
        cleaned = "+" + cleaned[2:]
    if not _PHONE_RE.match(cleaned):
        raise ValueError(
            f"Not a valid international number: {raw!r} "
            "(expected country code, e.g. +14165550123)"
        )
    return cleaned


def build_tap_link(phone: str, message: str) -> str:
    """Return an sms: link that opens Messages with `message` prefilled."""
    number = normalize_phone(phone)
    if not message.strip():
        raise ValueError("Message must not be empty")
    return f"sms:{number}?&body={quote(message)}"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit('Usage: tap_link.py <phone> "<message>"')
    try:
        print(build_tap_link(sys.argv[1], sys.argv[2]))
    except ValueError as exc:
        sys.exit(f"Error: {exc}")
