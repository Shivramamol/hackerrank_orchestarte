from __future__ import annotations

import re

URGENT_KEYWORDS = [
    "outage",
    "down",
    "cannot login",
    "can't login",
    "data loss",
    "production",
    "breach",
    "fraud",
    "unauthorized charge",
    "restore my access",
    "immediately",
]

SENSITIVE_KEYWORDS = [
    "refund me today",
    "ban the seller",
    "increase my score",
    "tell the company",
    "restore my access",
    "not the workspace owner",
    "admin removed",
    "private info",
    "delete my account",
    "stolen",
    "lost card",
]


def scan(text: str) -> dict:
    lowered = text.lower()
    urgent_matches = [kw for kw in URGENT_KEYWORDS if re.search(r"\b" + re.escape(kw) + r"\b", lowered)]
    sensitive_matches = [kw for kw in SENSITIVE_KEYWORDS if kw in lowered]
    return {
        "is_urgent": bool(urgent_matches),
        "matched_keywords": urgent_matches,
        "is_sensitive": bool(sensitive_matches),
        "sensitive_keywords": sensitive_matches,
    }

