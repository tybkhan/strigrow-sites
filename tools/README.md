# Tools

## SMS / iMessage tap-link builder

Builds a tappable `sms:` link with a prefilled message, so one tap on a
phone opens Messages with the text ready to send.

```bash
python3 tools/tap_link.py +14165550123 "Hi, do you cover my area?"
# sms:+14165550123?&body=Hi%2C%20do%20you%20cover%20my%20area%3F
```

Phone numbers are normalized (spaces, dashes and brackets removed) and
validated first, so a bad number fails loudly instead of producing a
dead link.

## Lead-list dedupe

Cleans a lead CSV before outreach: keeps the first row per phone
number (formatting differences still count as duplicates), drops
do-not-contact numbers from a blocklist (e.g. people who replied
STOP), and reports invalid numbers instead of silently keeping them.

```bash
python3 tools/lead_dedupe.py leads.csv --blocklist stop.txt > clean.csv
# stderr: kept 82, duplicates 3, blocked 1, invalid 0
```

## Send-window check

Checks the lead's local time before messaging, so outreach does not
land in the middle of their night. Default window 09:00-20:00 local,
configurable per campaign; exit code 1 when outside the window, so
it can gate a sending script.

```bash
python3 tools/send_window.py America/Toronto
python3 tools/send_window.py Europe/London --start 10 --end 16
# Europe/London 2026-12-23 14:32 GMT -> inside window (10:00-16:00)
```

## SMS segment counter

Counts how many billed SMS segments a message will use. Plain GSM-7
text fits 160 characters per segment, but one smart quote, em dash or
emoji switches the whole message to UCS-2 (70 per segment), so a
150-character text can quietly cost 3 segments. This names the
characters forcing UCS-2 so they can be swapped before sending.

```bash
python3 tools/sms_segments.py "Hi, do you cover my area?"
# GSM-7, 25/160 units, 1 segment, 135 left
python3 tools/sms_segments.py --file message.txt
```

Tests: `python3 -m unittest discover -s tests -v`

## Reply classifier

Sorts a short outreach reply into opt-out, wrong number,
not-interested, interested, question, or unclear — in that safety
order, so "thanks, but stop" is never treated as interest and an
opt-out is never answered. Anything it cannot place goes to a human.

```bash
python3 tools/reply_classifier.py "STOP"
# opt_out (do_not_contact)
python3 tools/reply_classifier.py "Sure, send it over"
# interested (reply)
```

## Follow-up scheduler

Works out when to follow up an outreach thread from the reply
category: interested/question/unclear after 1 business day, no reply
after 3 business days, and never for opt-out, wrong number, or
not-interested. Weekends are skipped so a follow-up does not land
while a small business is closed.

```bash
python3 tools/follow_up.py 2026-12-24 no_reply
# 2026-12-29 (3 business day(s) later)
python3 tools/follow_up.py 2026-12-24 opt_out
# never (do not contact)
```

## Lead score

Scores a local-business lead 0-100 by signs it can actually pay:
review volume, rating, a small team, ads already running, and a
textable number. Every point is explained, so a lead list can be
worked best-first. A business that already has a website is marked
skip for a no-website offer, however strong it is.

```bash
python3 tools/lead_score.py --reviews 84 --rating 4.9 --team 4 --ads --textable
# 95/100 high (reviews +25, rating +20, team +20, ads +20, textable +10)
```

## Client math

Works out how many monthly clients a revenue target really needs when
the price is billed in one currency and the target is in another:
per-client value, clients needed (rounded up, never down), what that
many clients bring in, and an optional buffer so one cancellation
does not drop the month below target.

```bash
python3 tools/client_math.py --target 70000 --price 149 --rate 62
# per client: 9238.00 | clients needed: 8 | monthly: 73904.00 (surplus 3904.00)
python3 tools/client_math.py --target 70000 --price 149 --rate 62 --buffer 1
# per client: 9238.00 | clients needed: 9 | monthly: 83142.00 (surplus 13142.00)
```

## Preview slug

Builds the slug for a client homepage preview link from the business
name and city: accents normalised, "&" becomes "and", punctuation
dropped, length capped at a word boundary so the link still reads
like a name when pasted into a text.

```bash
python3 tools/preview_slug.py "Quality Home Renovation" Belleville
# quality-home-renovation-belleville-preview
python3 tools/preview_slug.py "Café & Fils" Montréal
# cafe-and-fils-montreal-preview
```
