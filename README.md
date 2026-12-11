# Input Follow-up Agent

Get a delivery commitment from the experts your project depends on, then prepare one check-in before the promised date.

## Try it

```sh
git clone https://github.com/marinecabaud/input-followup-agent.git
cd input-followup-agent
python3 demo.py
```

Open `demo.html` in a browser for the interactive product prototype. It runs on fictional data and stores edits in the browser. The prototype and Gmail runner are independent.

## Try the Gmail runner

Use Python 3.10 or later. Set up an OAuth desktop client with Gmail API enabled and save its downloaded credentials as `private/credentials.json`. For a personal Google account, configure an External testing app with your own account as a test user. Review your employer’s installation requirements before connecting a work account. [Google Gmail Python quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python)

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
mkdir -m 700 private
cp requests.example.json private/requests.json
```

Configure your authorized email, local timezone and one record per request using the Gmail API IDs for the thread and the original sent message. List candidates with the commands below. Choose a targeted query using the recipient and subject. Only include already-sent requests, with one expert per thread.

```sh
python3 lookup.py 'in:sent to:camille@example.com subject:Accessibility'
python3 followup.py
python3 followup.py --drafts
```

The preview uses Gmail read access. Draft mode additionally asks for compose access and creates drafts, which you review and send from Gmail. Both access tokens stay in `private/`. The first authorization needs an interactive browser. The runner is invoked on demand, so an action appears when you run it on its due day. The demo UI illustrates the review queue and does not share state with Gmail.

On `review_reply`, read the reply in Gmail and add its `reply_id` as `reviewed_reply_id` in your private record. Set `confirmed` to an ISO date when the expert has committed, clear it to resume follow-up after an inconclusive reply, or set `delivered` to true to close the request. An ambiguous reply, an attachment, or an unrecognized sender pauses the runner until you review it. Only narrowly worded ISO-date commitments are recognized automatically in this version.

## Case study

- [Product brief](PRD.md)
- [Architecture and code tour](docs/architecture.md)
- [Changelog](CHANGELOG.md)

The offline replay passes 16 of 16 policy examples. Live Gmail OAuth, delivery detection, cross-channel messages, automatic preference learning and scheduled push notifications still need validation or implementation.
