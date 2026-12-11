"""Decide the next follow-up for one explicitly tracked request."""
import re
from datetime import date, timedelta

CADENCE = {"light": 7, "standard": 3, "frequent": 2}


def explicit_commitment(body):
    # Stop before quoted history and accept one tightly scoped commitment.
    lines = []
    for line in body.splitlines():
        if line.startswith(">") or re.match(r"^(On .+ wrote:|Le .+ a écrit :)", line):
            break
        lines.append(line.strip())
    message = "\n".join(lines)
    found = re.fullmatch(
        r"(?:I (?:will|can) (?:send|deliver) it by|Je (?:peux|vais) (?:te )?(?:envoyer|livrer) (?:ça |cela )?(?:le|pour le)) (\d{4}-\d{2}-\d{2})[.!]?",
        message.strip(), re.IGNORECASE,
    )
    if found:
        try:
            return date.fromisoformat(found[1])
        except ValueError:
            pass
    return None


def decide(item, today, outbound, latest_reply=None, open_draft=False):
    if item.get("delivered"):
        return "done"
    if latest_reply and latest_reply.get("attachment") and not latest_reply.get("reviewed"):
        return "review_reply"
    confirmed = item.get("confirmed")
    if latest_reply and not latest_reply.get("reviewed"):
        commitment = explicit_commitment(latest_reply["body"])
        if not commitment or commitment < latest_reply["day"]:
            return "review_reply"
        confirmed = commitment.isoformat()

    deadline = date.fromisoformat(item["deadline"])
    if confirmed and date.fromisoformat(confirmed) > deadline:
        return "at_risk"
    if today >= deadline:
        return "deadline_reached"
    if open_draft:
        return "draft_exists"
    if item.get("channel", "gmail") != "gmail":
        return "use_preferred_channel"
    if confirmed:
        promised = date.fromisoformat(confirmed)
        if today > promised:
            return "commitment_missed"
        if today == promised - timedelta(days=1) and outbound < today:
            return "confirm_tomorrow"
        return "wait"
    cadence = item.get("cadence", "standard")
    if cadence == "no_nudge":
        return "wait"
    next_nudge = min(outbound + timedelta(days=CADENCE[cadence]), deadline - timedelta(days=1))
    return "ask_eta" if today >= next_nudge and outbound < today else "wait"


def draft_text(item, action):
    name, deliverable, deadline = (item[key] for key in ("name", "input", "deadline"))
    if item.get("language") == "fr":
        if action == "confirm_tomorrow":
            return f"Hello {name}, petit check pour {deliverable}. C’est toujours bon pour demain ? Merci !"
        return (f"Hello {name}, est-ce que tu peux me confirmer que tu peux prendre en charge {deliverable} "
                f"et me donner de la visibilité sur quand tu pourras me l’envoyer ? "
                f"J’en ai besoin au plus tard le {deadline}. Merci !")
    if action == "confirm_tomorrow":
        return f"Hi {name}, quick check on {deliverable}. Are we still on for tomorrow? Thanks!"
    return (f"Hi {name}, could you confirm you can take on {deliverable} and let me know "
            f"when you can send it over? I need it by {deadline}. Thanks!")
