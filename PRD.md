# Input Follow-up Agent

Product and project managers need answers from several experts to deliver on time. Each person has a different channel and cadence. The PM spends time remembering who owes what, asking for visibility, and deciding when another message would help.

## Job to be done

When I depend on an expert, help me confirm ownership and get a realistic delivery date before my project deadline. Once I have a commitment, prepare one check-in the day before. Surface risks that need my decision.

## First release

- Track one expert, one deliverable, one Gmail thread, one hard deadline.
- Start from a request the PM has already sent. Identify the original message and reject threads that cannot be verified.
- Configure a cadence of 2, 3, or 7 days, or skip recurring reminders. A reminder before the deadline can move earlier when the selected cadence would miss it.
- Keep the expert’s preferred channel visible. Route Slack and Teams to the PM as manual actions.
- Ask for both ownership confirmation and a date. Keep the hard deadline in the draft.
- Once a date is confirmed, pause recurring follow-ups and prepare one reminder the prior day. Flag promised dates outside the needed window.
- Pause on ambiguous replies or possible delivery via attachment. The PM can confirm a date, resume, or close the item.
- Start with proposed actions and Gmail drafts. The PM sends from Gmail.

## Agent inbox

The prototype shows suggested actions with the reason and draft, tracked items, and editable rules. The PM can also enter a new follow-up directly. Future discovery should suggest candidates from selected sent messages and ask the PM to confirm owner, deliverable, and deadline. The initial live Gmail runner tracks explicitly enrolled requests.

## Measure

Compare active PM time spent on follow-ups and the share of required inputs received by the hard deadline against a manual baseline. Track time to first usable commitment, drafts approved with minor edits, unnecessary reminders after a commitment, ambiguous replies escalated, and incorrect recipients. In a pilot, inspect both silent failures and unwanted nudges with a daily sample of threads.

## Open product decisions

Validate how often experts change channels, how many examples are needed to infer a cadence, and whether PMs want reminders on nonworking days. Learn from observable patterns and confirmed preferences, and preserve the PM’s ability to override the rule for each dependency.
