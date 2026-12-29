"""Build a clean, predictable slug for a client homepage preview.

Preview links get pasted into texts, so the slug has to be short,
lowercase and free of characters that break in a URL. Business names
arrive messy ("Quality Home Renovation!", "Café & Fils", "A  B
Plumbing"), so this normalises accents, turns "&" into "and", drops
punctuation, collapses repeated separators and caps the length
without cutting a word in half. Adding the city keeps two businesses
with the same name in different towns from colliding.

Usage:
    python3 tools/preview_slug.py "Quality Home Renovation" Belleville
    # quality-home-renovation-belleville-preview
    python3 tools/preview_slug.py "Café & Fils" Montréal
    # cafe-and-fils-montreal-preview
"""

import argparse
import re
import sys
import unicodedata


def slugify(text):
    """Return text as a lowercase, hyphen-separated ASCII slug."""
    if text is None:
        raise ValueError("text is required")
    normalised = unicodedata.normalize("NFKD", str(text))
    ascii_text = normalised.encode("ascii", "ignore").decode("ascii")
    ascii_text = ascii_text.replace("&", " and ")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_text).strip("-").lower()
    slug = re.sub(r"-{2,}", "-", slug)
    if not slug:
        raise ValueError(f"no usable characters in {text!r}")
    return slug


def preview_slug(business, city=None, max_length=60):
    """Return "<business>[-<city>]-preview", at most max_length chars.

    The "-preview" suffix is never cut; the business/city part is
    shortened at a word boundary instead, so the link still reads
    like a name rather than ending mid-word.
    """
    if max_length < len("x-preview"):
        raise ValueError("max_length is too small for a preview slug")
    parts = [slugify(business)]
    if city:
        parts.append(slugify(city))
    base = "-".join(parts)
    suffix = "-preview"
    room = max_length - len(suffix)
    if len(base) > room:
        cut = base[:room].rstrip("-")
        if "-" in cut:
            cut = cut.rsplit("-", 1)[0]
        base = cut or base[:room]
    return base + suffix


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("business", help="business name, e.g. 'Quality Home Renovation'")
    parser.add_argument("city", nargs="?", default=None, help="city, to avoid collisions")
    parser.add_argument("--max-length", type=int, default=60,
                        help="maximum slug length (default 60)")
    args = parser.parse_args(argv)
    try:
        print(preview_slug(args.business, args.city, args.max_length))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
