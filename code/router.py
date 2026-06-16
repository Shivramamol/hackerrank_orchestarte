from __future__ import annotations

from schemas import Ticket


PRODUCT_KEYWORDS = {
    "hackerrank": [
        "hackerrank",
        "assessment",
        "candidate",
        "test invite",
        "proctor",
        "score",
        "reinvite",
        "interview",
        "screen",
    ],
    "claude": [
        "claude",
        "anthropic",
        "conversation",
        "chat",
        "workspace",
        "team seat",
        "temporary chat",
        "artifact",
        "console",
    ],
    "visa": [
        "visa",
        "card",
        "merchant",
        "charge",
        "refund",
        "traveller",
        "traveler",
        "cheque",
        "stolen",
        "dispute",
    ],
}


def detect(ticket: Ticket) -> str:
    company = (ticket.company or "").strip().lower()
    if "hackerrank" in company:
        return "hackerrank"
    if "claude" in company or "anthropic" in company:
        return "claude"
    if "visa" in company:
        return "visa"

    text = ticket.text.lower()
    scores = {
        product: sum(1 for keyword in keywords if keyword in text)
        for product, keywords in PRODUCT_KEYWORDS.items()
    }
    product, score = max(scores.items(), key=lambda item: item[1])
    return product if score > 0 else "hackerrank"

