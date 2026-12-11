"""Offline replay of representative follow-up decisions."""
from datetime import date

from policy import decide

today = date(2026, 12, 11)
sent = date(2026, 12, 8)
base = {"deadline": "2026-12-18"}
promised = {"body": "I will send it by 2026-12-12", "day": sent}
cases = [
    ("ask for an ETA after three days", {}, None, False, "ask_eta"),
    ("light cadence waits", {"cadence": "light"}, None, False, "wait"),
    ("no recurring nudges", {"cadence": "no_nudge"}, None, False, "wait"),
    ("queue work for preferred channel", {"channel": "teams"}, None, False, "use_preferred_channel"),
    ("reminder one day before commitment", {}, promised, False, "confirm_tomorrow"),
    ("committed expert is left alone", {"confirmed": "2026-12-15"}, None, False, "wait"),
    ("late promise is surfaced", {"confirmed": "2026-12-20"}, None, False, "at_risk"),
    ("past commitment is surfaced", {"confirmed": "2026-12-10"}, None, False, "commitment_missed"),
    ("ambiguous reply pauses", {}, {"body": "Hopefully next week", "day": sent}, False, "review_reply"),
    ("attachment pauses", {}, dict(promised, attachment=True), False, "review_reply"),
    ("existing draft prevents duplicates", {}, None, True, "draft_exists"),
    ("delivered input closes tracking", {"delivered": True}, None, False, "done"),
    ("quoted promise is ignored", {}, {"body": "Thanks!\n> I will send it by 2026-12-12", "day": sent}, False, "review_reply"),
    ("deadline has arrived", {"deadline": "2026-12-11"}, None, False, "deadline_reached"),
    ("invalid promise pauses", {}, {"body": "I will send it by 2026-02-30", "day": sent}, False, "review_reply"),
    ("reviewed reply allows manual confirmation", {"confirmed": "2026-12-12"}, dict(promised, reviewed=True), False, "confirm_tomorrow"),
]


if __name__ == "__main__":
    passed = 0
    for description, changes, reply, draft, expected in cases:
        actual = decide(dict(base, **changes), today, sent, reply, draft)
        passed += actual == expected
        print(f"{'PASS' if actual == expected else 'FAIL'} {description}: {actual}")
    print(f"{passed}/{len(cases)} passed")
    raise SystemExit(passed != len(cases))
