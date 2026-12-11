# Architecture and code tour

```mermaid
flowchart TD
    A["PM registers request and deadline"] --> B["Read selected Gmail thread"]
    B --> C{"Classify state and due date"}
    C --> D["Wait or close"]
    C --> E["Review ambiguity or deadline risk"]
    C --> F["Preview proposed follow-up"]
    F --> G["Create Gmail draft on request"]
    G --> H["PM reviews and sends"]
```

- [followup.py](../followup.py) validates the account and input records, runs the policy, and writes drafts only in explicit draft mode.
- [gmail.py](../gmail.py) reads thread messages, excludes drafts from response evaluation, verifies the original outbound message, and builds a threaded draft for the intended recipient.
- [policy.py](../policy.py) decides whether to wait, ask for visibility, remind, or request PM review. The rules are deterministic. The strict text matcher abstains on most natural language replies by design.
- [lookup.py](../lookup.py) finds API identifiers for a targeted search over sent messages.
- [demo.py](../demo.py) replays 16 synthetic decision cases. The first local run passed 16/16. It exercises policy outcomes, with no Gmail calls.
- [demo.html](../demo.html) models a PM-facing review queue and rule editor with fictional requests. Interactions are local to the browser and illustrated using simulated events.

Before a draft write, the runner rechecks the thread history and reserves the operation in SQLite. Gmail and SQLite do not share a transaction. If Gmail fails or a response times out, the reservation blocks duplicates. Inspect Gmail manually for the draft before retrying that action. A reply can still arrive between the recheck and the draft write, which is one reason a human reviews the draft before sending it.

Thread IDs and draft status appear in local diagnostic output. Mail bodies are processed locally. Gmail scopes apply at the account level while the runner only fetches configured threads. There is no runtime AI provider in this version.
