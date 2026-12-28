"""Work out how many monthly clients a revenue target really needs.

A price in one currency and a target in another hides the real number
of clients: CAD 149/month sounds small until it is set against a
rupee target at today's rate. This does that arithmetic honestly —
per-client value, clients needed (rounded up, never down), what that
many clients actually bring in, and an optional buffer client or two
so one cancellation does not drop the month below target.

Usage:
    python3 tools/client_math.py --target 70000 --price 149 --rate 62
    # per client: 9238.00 | clients needed: 8 | monthly: 73904.00 (surplus 3904.00)
    python3 tools/client_math.py --target 70000 --price 149 --rate 62 --buffer 1
    # per client: 9238.00 | clients needed: 9 | monthly: 83142.00 (surplus 13142.00)
"""

import argparse
import math
import sys


def plan(target, price, rate, buffer_clients=0):
    """Return the client count needed to reach a monthly target.

    target is in the home currency, price is what one client pays per
    month in the billing currency, and rate converts one billing unit
    into home currency. buffer_clients adds spare clients on top of
    the minimum so churn does not immediately break the target.
    """
    if target <= 0:
        raise ValueError("target must be positive")
    if price <= 0:
        raise ValueError("price must be positive")
    if rate <= 0:
        raise ValueError("rate must be positive")
    if buffer_clients < 0:
        raise ValueError("buffer_clients must not be negative")

    per_client = price * rate
    minimum = math.ceil(target / per_client)
    clients = minimum + buffer_clients
    monthly = clients * per_client
    return {
        "per_client": per_client,
        "minimum_clients": minimum,
        "clients": clients,
        "monthly": monthly,
        "surplus": monthly - target,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=float, required=True,
                        help="monthly target in home currency")
    parser.add_argument("--price", type=float, required=True,
                        help="monthly price per client, billing currency")
    parser.add_argument("--rate", type=float, required=True,
                        help="home-currency value of one billing unit")
    parser.add_argument("--buffer", type=int, default=0,
                        help="extra clients beyond the minimum")
    args = parser.parse_args(argv)
    try:
        result = plan(args.target, args.price, args.rate, args.buffer)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"per client: {result['per_client']:.2f} | "
          f"clients needed: {result['clients']} | "
          f"monthly: {result['monthly']:.2f} "
          f"(surplus {result['surplus']:.2f})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
