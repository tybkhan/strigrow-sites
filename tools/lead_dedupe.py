"""Clean a lead list: drop duplicate and do-not-contact phone numbers.

Reads a CSV with a ``phone`` column, keeps the first row for each
normalized number, and drops rows whose number is on a blocklist
(one number per line, e.g. people who replied STOP). The cleaned CSV
goes to stdout; a short summary goes to stderr.

Usage:
    python3 tools/lead_dedupe.py leads.csv --blocklist stop.txt > clean.csv
"""

import argparse
import csv
import sys

from tap_link import normalize_phone


def dedupe_leads(rows, blocked=()):
    """Split lead rows into (kept, duplicates, blocked_rows, invalid).

    ``rows`` is an iterable of dicts with a ``phone`` key. ``blocked``
    is an iterable of phone numbers in any format. Kept rows get their
    phone rewritten in normalized form; order is preserved.
    """
    blocked_numbers = {normalize_phone(number) for number in blocked if number.strip()}
    seen = set()
    kept, duplicates, blocked_rows, invalid = [], [], [], []
    for row in rows:
        try:
            number = normalize_phone(row.get("phone", ""))
        except ValueError:
            invalid.append(row)
            continue
        if number in blocked_numbers:
            blocked_rows.append(row)
        elif number in seen:
            duplicates.append(row)
        else:
            seen.add(number)
            kept.append({**row, "phone": number})
    return kept, duplicates, blocked_rows, invalid


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", help="CSV file with a phone column")
    parser.add_argument(
        "--blocklist",
        help="Text file with one do-not-contact number per line",
    )
    args = parser.parse_args(argv)

    blocked = []
    if args.blocklist:
        with open(args.blocklist, encoding="utf-8") as handle:
            blocked = [line.strip() for line in handle if line.strip()]

    with open(args.csv_file, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or "phone" not in reader.fieldnames:
            sys.exit("Error: CSV must have a 'phone' column")
        fieldnames = reader.fieldnames
        rows = list(reader)

    kept, duplicates, blocked_rows, invalid = dedupe_leads(rows, blocked)

    writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(kept)
    print(
        f"kept {len(kept)}, duplicates {len(duplicates)}, "
        f"blocked {len(blocked_rows)}, invalid {len(invalid)}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
