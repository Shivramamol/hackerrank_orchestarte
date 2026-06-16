from __future__ import annotations

import re
from html import unescape

from config import ESCALATION_RESPONSE, OUT_OF_SCOPE_RESPONSE
from schemas import Document, EscalationDecision, Ticket


def _sentence_split(text: str) -> list[str]:
    pieces = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in pieces if len(p.strip()) > 20]


def _clean_sentence(sentence: str) -> str:
    sentence = unescape(sentence)
    sentence = re.sub(r"\s+", " ", sentence).strip()
    sentence = re.sub(r"https?://\S+", "", sentence).strip()
    sentence = re.sub(r"---\s*title:.*", "", sentence).strip()
    sentence = re.sub(r"!\S+\.(?:png|jpg|jpeg|gif)", "", sentence, flags=re.I).strip()
    sentence = sentence.replace("â€™", "'").replace("â€“", "-").replace("Ã ", "a")
    return sentence


def draft(ticket: Ticket, retrieved_docs: list[Document], escalation: EscalationDecision, request_type: str) -> str:
    if escalation.escalate:
        return ESCALATION_RESPONSE
    if request_type == "invalid":
        if any(term in ticket.text.lower() for term in ["thank", "thanks"]):
            return "Happy to help"
        return OUT_OF_SCOPE_RESPONSE
    if not retrieved_docs:
        return ESCALATION_RESPONSE

    lowered = ticket.text.lower()
    candidate_sentences: list[str] = []
    query_terms = {term for term in re.findall(r"[a-z0-9']+", lowered) if len(term) > 3}
    for doc in retrieved_docs:
        for sentence in _sentence_split(doc.text):
            clean = _clean_sentence(sentence)
            terms = set(re.findall(r"[a-z0-9']+", clean.lower()))
            if len(query_terms & terms) >= 2:
                candidate_sentences.append(clean)
            if len(candidate_sentences) >= 3:
                break
        if len(candidate_sentences) >= 3:
            break

    if not candidate_sentences:
        first = _sentence_split(retrieved_docs[0].text)
        candidate_sentences = [_clean_sentence(s) for s in first[:3]]

    answer = " ".join(candidate_sentences[:3]).strip()
    if not answer:
        return "I found a relevant support article, but the answer is not clear enough to summarize safely. Please contact support for help."
    return answer
