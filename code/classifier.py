from __future__ import annotations

from collections import Counter

from schemas import ClassificationResult, Document, Ticket


def _request_type(text: str, signals: dict) -> str:
    lowered = text.lower()
    if any(token in lowered for token in ["down", "outage", "not working", "error", "pages are accessible"]):
        return "bug"
    if not any(
        token in lowered
        for token in [
            "hackerrank",
            "claude",
            "visa",
            "test",
            "candidate",
            "card",
            "workspace",
            "conversation",
            "cheque",
            "assessment",
            "site",
        ]
    ):
        return "invalid"
    if any(token in lowered for token in ["feature request", "can you add", "would like a feature", "new feature"]):
        return "feature_request"
    if any(token in lowered for token in ["bug", "broken"]):
        return "bug"
    if signals.get("is_urgent") and any(token in lowered for token in ["down", "outage", "cannot login"]):
        return "bug"
    return "product_issue"


def _area_from_text(ticket: Ticket, retrieved_docs: list[Document]) -> str:
    text = ticket.text.lower()
    if ticket.product == "hackerrank":
        if "community" in text or "delete my account" in text or "password" in text:
            return "community"
        if any(term in text for term in ["test", "candidate", "invite", "reinvite", "assessment", "variant", "score", "proctor"]):
            return "screen"
        return "screen"
    if ticket.product == "claude":
        if any(term in text for term in ["private", "privacy", "delete", "temporary chat", "data"]):
            return "privacy"
        if any(term in text for term in ["workspace", "team", "seat", "admin", "owner"]):
            return "account_management"
        return "conversation_management"
    if ticket.product == "visa":
        if any(term in text for term in ["traveller", "traveler", "cheque", "travel"]):
            return "travel_support"
        if any(term in text for term in ["fraud", "unauthorized", "stolen", "lost card", "card stolen"]):
            return "general_support"
        if any(term in text for term in ["merchant", "wrong product", "refund", "dispute"]):
            return "dispute_resolution"
        return "general_support"
    if retrieved_docs:
        return Counter(doc.product_area for doc in retrieved_docs).most_common(1)[0][0]
    return "general_support"


def classify(ticket: Ticket, urgency: dict, retrieved_docs: list[Document]) -> ClassificationResult:
    req_type = _request_type(ticket.text, urgency)
    if req_type == "invalid":
        return ClassificationResult(
            product_area="conversation_management",
            status="Replied",
            request_type="invalid",
            confidence=0.9,
            justification="The request is outside the supported HackerRank, Claude, and Visa support domains.",
            reasoning="Out-of-scope questions should receive a brief refusal rather than a corpus-grounded answer.",
        )

    area = _area_from_text(ticket, retrieved_docs)
    confidence = 0.75 if retrieved_docs else 0.25
    if urgency.get("is_sensitive"):
        confidence -= 0.15
    return ClassificationResult(
        product_area=area,
        status="Replied",
        request_type=req_type,
        confidence=max(0.0, min(1.0, confidence)),
        justification=f"The ticket is about {ticket.product} support and matches the {area} area.",
        reasoning=f"Classified as {req_type} because the issue asks for product support in {area}.",
    )
