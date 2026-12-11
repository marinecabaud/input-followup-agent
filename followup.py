"""Preview due reminders, or create Gmail drafts with --drafts."""
import argparse
import json
import re
import sqlite3
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from gmail import connect, create_draft, inspect
from policy import CADENCE, decide, draft_text


def run_live(args):
    config = json.loads(args.config.read_text())
    timezone = ZoneInfo(config["timezone"])
    today = datetime.now(timezone).date()
    items = config["requests"]
    if len({item["thread_id"] for item in items}) != len(items):
        raise ValueError("Track one request per Gmail thread")
    for item in items:
        if not re.fullmatch(r"[\w.!#$%&'*+/=?^`{|}~-]+@[\w.-]+\.[A-Za-z]{2,}", item["email"], re.ASCII):
            raise ValueError("Each request requires one plain recipient email")
        date.fromisoformat(item["deadline"])
        if item.get("confirmed"):
            date.fromisoformat(item["confirmed"])
        if item.get("cadence", "standard") not in (*CADENCE, "no_nudge"):
            raise ValueError("Invalid cadence")
    state = args.config.resolve().parent
    api = connect(state, args.drafts)
    account = api.getProfile(userId="me").execute()["emailAddress"]
    if account.lower() != config["account"].lower():
        raise ValueError("The authorized Gmail account differs from the configured account")
    errors = 0
    for item in items:
        try:
            process(api, item, today, timezone, state, account, args.drafts)
        except Exception as error:
            # API errors may embed email data. Print only the error type.
            print(json.dumps({"thread": item["thread_id"], "error": type(error).__name__}))
            errors += 1
    return int(errors > 0)


def process(api, item, today, timezone, state, account, write):
    thread_id = item["thread_id"]
    def read_thread():
        return api.threads().get(userId="me", id=thread_id, format="full").execute()

    thread = read_thread()
    outbound, reply, has_draft, anchor = inspect(thread, item, timezone)
    action = decide(item, today, outbound, reply, has_draft)
    result = {"thread": thread_id, "action": action}
    if action == "review_reply":
        result["reply_id"] = reply["id"]
    if action in ("ask_eta", "confirm_tomorrow"):
        body = draft_text(item, action)
        if write:
            result = write_draft(read_thread, thread, api, item, state, account, anchor, action, body)
        else:
            result["body"] = body
    print(json.dumps(result, ensure_ascii=False))


def write_draft(read_thread, thread, api, item, state, account, anchor, action, body):
    thread_id = item["thread_id"]
    key = json.dumps([account, thread_id, anchor["id"], action])
    result = {"thread": thread_id, "action": action}
    with sqlite3.connect(state / "drafts.sqlite3") as db:
        db.execute("CREATE TABLE IF NOT EXISTS attempts (key TEXT PRIMARY KEY, draft_id TEXT)")
        current = db.execute("SELECT draft_id FROM attempts WHERE key = ?", (key,)).fetchone()
        if current:
            return dict(result, action="already_attempted", draft_id=current[0])
        if read_thread()["historyId"] != thread["historyId"]:
            return dict(result, action="thread_changed")
        inserted = db.execute("INSERT OR IGNORE INTO attempts (key) VALUES (?)", (key,)).rowcount
        if not inserted:
            return dict(result, action="already_attempted")
        db.commit()
        # Reserve before calling Gmail. A timeout may have created a draft.
        draft_id = create_draft(api, thread_id, anchor, item["email"], body)
        db.execute("UPDATE attempts SET draft_id = ? WHERE key = ?", (draft_id, key))
        return dict(result, draft_id=draft_id)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("private/requests.json"))
    parser.add_argument("--drafts", action="store_true")
    args = parser.parse_args()
    return run_live(args)


if __name__ == "__main__":
    raise SystemExit(main())
