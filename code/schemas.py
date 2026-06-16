from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Document:
    text: str
    product: str
    source_file: str
    chunk_id: str
    product_area: str
    score: float = 0.0


@dataclass
class Ticket:
    issue: str
    subject: str = ""
    company: str = ""
    product: str | None = None

    @property
    def text(self) -> str:
        return " ".join(part.strip() for part in [self.subject, self.issue] if part and part.strip())


@dataclass
class ClassificationResult:
    product_area: str
    status: str
    request_type: str
    confidence: float
    justification: str
    reasoning: str = ""


@dataclass
class EscalationDecision:
    escalate: bool
    reason: str


@dataclass
class AgentResponse:
    response: str
    product_area: str
    status: str
    request_type: str
    justification: str
    trace: dict = field(default_factory=dict)

