"""Gmail adapter. The only mailbox write is creating a draft."""
import base64
import os
from datetime import datetime
from email.message import EmailMessage
from email.utils import getaddresses, parseaddr

READ = "https://www.googleapis.com/auth/gmail.readonly"
COMPOSE = "https://www.googleapis.com/auth/gmail.compose"


def connect(state, write):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build

    scopes = [READ, COMPOSE] if write else [READ]
    token = state / ("draft-token.json" if write else "read-token.json")
    creds = Credentials.from_authorized_user_file(str(token), scopes) if token.exists() else None
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(str(state / "credentials.json"), scopes)
        creds = flow.run_local_server(port=0)
    descriptor = os.open(token, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        stream.write(creds.to_json())
    return build("gmail", "v1", credentials=creds, cache_discovery=False).users()


def headers(message):
    return {entry["name"].lower(): entry["value"] for entry in message["payload"]["headers"]}


def parts(payload):
    yield payload
    for child in payload.get("parts", []):
        yield from parts(child)


def inspect(thread, item, timezone):
    def day(message):
        return datetime.fromtimestamp(int(message["internalDate"]) / 1000, timezone).date()

    messages = sorted(thread["messages"], key=lambda message: int(message["internalDate"]))
    drafts = any("DRAFT" in message.get("labelIds", []) for message in messages)
    sent = [
        message for message in messages
        if "SENT" in message.get("labelIds", [])
        and item["email"].lower() in {
            address.lower() for _, address in getaddresses([headers(message).get("to", "")])
        }
    ]
    originals = [m for m in sent if m["id"] == item["request_message_id"]]
    if len(originals) != 1:
        raise ValueError("Original request was not a sent message addressed to the configured contact")
    original = originals[0]
    active = [m for m in messages if int(m["internalDate"]) > int(original["internalDate"])
              and "DRAFT" not in m.get("labelIds", [])]
    latest = active[-1] if active else original
    reply = None
    # Any inbound activity since the original is relevant, even after we reply ourselves.
    inbound = [m for m in active if "SENT" not in m.get("labelIds", [])]
    if inbound:
        message = inbound[-1]
        payloads = list(parts(message["payload"]))
        body = ""
        if parseaddr(headers(message).get("from", ""))[1].lower() == item["email"].lower():
            for payload in payloads:
                encoded = payload.get("body", {}).get("data", "")
                if payload.get("mimeType") == "text/plain" and encoded and not payload.get("filename"):
                    body = base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4)).decode("utf-8", errors="replace")
                    break
        reply = {
            "id": message["id"], "day": day(message), "body": body,
            "reviewed": item.get("reviewed_reply_id") == message["id"],
            "attachment": any(p.get("filename") or p.get("body", {}).get("attachmentId")
                              for p in payloads),
        }
    return day(sent[-1]), reply, drafts, latest


def create_draft(api, thread_id, anchor, recipient, body):
    original = headers(anchor)
    message_id = original.get("message-id")
    if not message_id or "subject" not in original:
        raise ValueError("Thread is missing reply headers")
    message = EmailMessage()
    message["To"] = recipient
    message["Subject"] = original["subject"]
    message["In-Reply-To"] = message_id
    message["References"] = " ".join(filter(None, (original.get("references"), message_id)))
    message.set_content(body)
    raw = base64.urlsafe_b64encode(message.as_bytes()).decode("ascii")
    return api.drafts().create(userId="me", body={"message": {"threadId": thread_id, "raw": raw}}).execute()["id"]
