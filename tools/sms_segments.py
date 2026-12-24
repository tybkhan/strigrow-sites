"""Count SMS segments before sending, so a message does not cost 3x.

An SMS is billed per segment. Plain GSM-7 text fits 160 characters in
one segment (153 each when concatenated), but a single character
outside the GSM-7 alphabet -- a smart quote, an em dash, an emoji --
switches the whole message to UCS-2, where one segment holds only
70 characters (67 concatenated). A 150-character outreach text with
one curly apostrophe quietly becomes 3 segments instead of 1.

This reports the encoding, the unit count, how many segments the
message will use, how much room is left in the last segment, and
which characters forced UCS-2, so they can be swapped for plain
equivalents before sending.

Usage:
    python3 tools/sms_segments.py "Hi, do you cover my area?"
    python3 tools/sms_segments.py --file message.txt
    # GSM-7, 25/160 units, 1 segment, 135 left
"""

import argparse
import sys

# GSM 03.38 basic character set (each character = 1 septet).
GSM7_BASIC = (
    "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞ\x1bÆæßÉ "
    "!\"#¤%&'()*+,-./0123456789:;<=>?¡"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿"
    "abcdefghijklmnopqrstuvwxyzäöñüà"
)
# GSM 03.38 extension table (each character = 2 septets: escape + code).
GSM7_EXTENSION = "^{}\\[~]|€\f"

GSM7_SINGLE, GSM7_CONCAT = 160, 153
UCS2_SINGLE, UCS2_CONCAT = 70, 67


def analyze(message):
    """Return segment facts for ``message`` as a dict.

    Keys: encoding ("GSM-7" or "UCS-2"), units (septets for GSM-7,
    UTF-16 code units for UCS-2), segments, remaining (units left in
    the last segment), non_gsm (sorted list of characters that forced
    UCS-2; empty for GSM-7 text).
    """
    non_gsm = sorted({ch for ch in message
                      if ch not in GSM7_BASIC and ch not in GSM7_EXTENSION})
    if non_gsm:
        encoding = "UCS-2"
        # Astral characters (most emoji) take a surrogate pair = 2 units.
        units = len(message.encode("utf-16-le")) // 2
        single, concat = UCS2_SINGLE, UCS2_CONCAT
    else:
        encoding = "GSM-7"
        units = sum(2 if ch in GSM7_EXTENSION else 1 for ch in message)
        single, concat = GSM7_SINGLE, GSM7_CONCAT

    if units <= single:
        segments = 1
        remaining = single - units
    else:
        segments = -(-units // concat)  # ceil
        remaining = segments * concat - units
    return {
        "encoding": encoding,
        "units": units,
        "segments": segments,
        "remaining": remaining,
        "non_gsm": non_gsm,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("message", nargs="?", help="Message text to check")
    parser.add_argument("--file", help="Read the message from this file instead")
    args = parser.parse_args(argv)

    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            message = fh.read().rstrip("\n")
    elif args.message is not None:
        message = args.message
    else:
        parser.error("give a message or --file")

    info = analyze(message)
    single = GSM7_SINGLE if info["encoding"] == "GSM-7" else UCS2_SINGLE
    print(
        f"{info['encoding']}, {info['units']}/{single} units, "
        f"{info['segments']} segment{'s' if info['segments'] != 1 else ''}, "
        f"{info['remaining']} left"
    )
    if info["non_gsm"]:
        chars = " ".join(repr(ch) for ch in info["non_gsm"])
        print(f"Non-GSM characters forcing UCS-2: {chars}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
