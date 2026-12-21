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

Tests: `python3 -m unittest discover -s tests -v`
