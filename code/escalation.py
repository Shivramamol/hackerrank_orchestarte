from __future__ import annotations

from config import CONFIDENCE_THRESHOLD, RETRIEVAL_MIN_SCORE
from schemas import ClassificationResult, Document, EscalationDecision, Ticket


def decide(ticket: Ticket, classification: ClassificationResult, urgency: dict, retrieved_docs: list[Document]) -> EscalationDecision:
    text = ticket.text.lower()
    if classification.request_type == "invalid":
        return EscalationDecision(False, "out_of_scope_reply")
    if any(term in text for term in ["site is down", "outage", "none of the pages are accessible"]):
        return EscalationDecision(True, "outage_signal")
    if any(
        term in text
        for term in [
            "increase my score",
            "tell the company",
            "restore my access immediately",
            "not the workspace owner",
            "refund me today",
            "ban the seller",
        ]
    ):
        return EscalationDecision(True, "high_risk_or_authority_required")
    if classification.confidence < CONFIDENCE_THRESHOLD:
        return EscalationDecision(True, "low_confidence")
    if not retrieved_docs:
        return EscalationDecision(True, "no_kb_match")
    if retrieved_docs[0].score < RETRIEVAL_MIN_SCORE:
        return EscalationDecision(True, "retrieval_low")
    return EscalationDecision(False, "auto_resolve")

