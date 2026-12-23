"""Check whether it is a polite local time to message a lead.

Outreach sent at 2am local time reads as spam and gets ignored (or
reported). Given the lead's IANA time zone, this reports their local
time and whether it falls inside a sending window (default 09:00 to
20:00 local, end exclusive). The window is configurable per campaign.

Usage:
    python3 tools/send_window.py America/Toronto
    python3 tools/send_window.py Europe/London --start 10 --end 16
    # Europe/London 14:32 -> inside window (10:00-16:00)
"""

import argparse
import sys
from datetime import datetime, time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def is_inside_window(local_time, start_hour=9, end_hour=20):
    """Return True if ``local_time`` is in [start_hour, end_hour).

    ``local_time`` is a ``datetime.time``. Hours must satisfy
    0 <= start_hour < end_hour <= 24.
    """
    if not 0 <= start_hour < end_hour <= 24:
        raise ValueError("window must satisfy 0 <= start < end <= 24")
    start = time(start_hour)
    if end_hour == 24:
        return local_time >= start
    return start <= local_time < time(end_hour)


def check(timezone_name, start_hour=9, end_hour=20, now=None):
    """Return (local_datetime, inside) for a lead's time zone.

    ``now`` is an aware datetime used as the current instant; it
    defaults to the real current time. Naive datetimes are rejected
    so a caller cannot silently compare the wrong clock.
    """
    try:
        zone = ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError(f"unknown time zone: {timezone_name!r}") from exc
    instant = now if now is not None else datetime.now(zone)
    if instant.tzinfo is None:
        raise ValueError("now must be timezone-aware")
    local = instant.astimezone(zone)
    return local, is_inside_window(local.time(), start_hour, end_hour)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timezone", help="Lead's IANA time zone, e.g. America/Toronto")
    parser.add_argument("--start", type=int, default=9, help="Window start hour (default 9)")
    parser.add_argument("--end", type=int, default=20, help="Window end hour, exclusive (default 20)")
    args = parser.parse_args(argv)

    try:
        local, inside = check(args.timezone, args.start, args.end)
    except ValueError as exc:
        sys.exit(f"Error: {exc}")

    verdict = "inside window" if inside else "OUTSIDE window - wait"
    print(
        f"{args.timezone} {local:%Y-%m-%d %H:%M %Z} -> {verdict} "
        f"({args.start:02d}:00-{args.end:02d}:00)"
    )
    return 0 if inside else 1


if __name__ == "__main__":
    sys.exit(main())
