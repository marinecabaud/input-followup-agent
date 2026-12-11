"""Find Gmail API IDs for explicitly targeted sent messages."""
import argparse
import json
from pathlib import Path

from gmail import connect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="specific Gmail search query")
    parser.add_argument("--private-dir", type=Path, default=Path("private"))
    args = parser.parse_args()
    api = connect(args.private_dir, False)
    matches = api.messages().list(userId="me", labelIds=["SENT"], q=args.query, maxResults=20).execute()
    for message in matches.get("messages", []):
        print(json.dumps({"thread_id": message["threadId"], "request_message_id": message["id"]}))


if __name__ == "__main__":
    main()
