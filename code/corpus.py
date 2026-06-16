from __future__ import annotations

import re
from html.parser import HTMLParser
from pathlib import Path

from config import CHUNK_OVERLAP, CHUNK_SIZE, DATA_DIR, PRODUCTS
from schemas import Document


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        if data.strip():
            self.parts.append(data.strip())

    def text(self) -> str:
        return " ".join(self.parts)


def _strip_html(raw: str) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(raw)
    return parser.text()


def clean_text(raw: str, suffix: str = "") -> str:
    if suffix.lower() in {".html", ".htm"}:
        raw = _strip_html(raw)
    raw = re.sub(r"(?s)^---\s.*?\s---", " ", raw)
    raw = re.sub(r"`{3}.*?`{3}", " ", raw, flags=re.S)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw)
    raw = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", raw)
    raw = re.sub(r"!\S+\.(?:png|jpg|jpeg|gif)", " ", raw, flags=re.I)
    raw = re.sub(r"_Last updated:[^_]+_", " ", raw)
    raw = re.sub(r"title_slug:\s*\"[^\"]+\"", " ", raw)
    raw = re.sub(r"article_slug:\s*\"[^\"]+\"", " ", raw)
    raw = re.sub(r"last_updated_[a-z_]+:\s*\"[^\"]+\"", " ", raw)
    raw = raw.replace("â€™", "'").replace("â€“", "-").replace("Ã ", "a")
    raw = re.sub(r"#+\s*", " ", raw)
    raw = re.sub(r"\s+", " ", raw)
    return raw.strip()


def infer_product_area(product: str, path: Path) -> str:
    relative = path.relative_to(DATA_DIR / product)
    parts = [p.lower().replace("-", "_") for p in relative.parts[:-1]]
    if product == "hackerrank":
        return parts[0] if parts else "general_support"
    if product == "claude":
        if any("privacy" in p or "account" in p for p in parts):
            return "privacy"
        if any("conversation" in p or "chat" in p for p in parts):
            return "conversation_management"
        if any("billing" in p or "pricing" in p or "subscription" in p for p in parts):
            return "billing"
        if any("troubleshooting" in p for p in parts):
            return "troubleshooting"
        return "conversation_management"
    if product == "visa":
        joined = "/".join(parts)
        if "travel" in joined or "cheque" in joined:
            return "travel_support"
        if "fraud" in joined or "security" in joined:
            return "fraud_protection"
        if "dispute" in joined:
            return "dispute_resolution"
        if "small_business" in joined or "merchant" in joined:
            return "small_business"
        return "general_support"
    return "general_support"


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    words = text.split()
    if not words:
        return []
    chunks: list[str] = []
    step = max(1, size - overlap)
    for start in range(0, len(words), step):
        chunk = " ".join(words[start : start + size])
        if chunk:
            chunks.append(chunk)
        if start + size >= len(words):
            break
    return chunks


def load_corpus() -> list[Document]:
    docs: list[Document] = []
    for product in PRODUCTS:
        base = DATA_DIR / product
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in {".txt", ".md", ".html", ".htm"}:
                continue
            try:
                raw = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            text = clean_text(raw, path.suffix)
            area = infer_product_area(product, path)
            for i, chunk in enumerate(chunk_text(text)):
                docs.append(
                    Document(
                        text=chunk,
                        product=product,
                        source_file=str(path.relative_to(DATA_DIR)),
                        chunk_id=f"{product}:{len(docs)}:{i}",
                        product_area=area,
                    )
                )
    return docs
