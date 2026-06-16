from __future__ import annotations

from config import TOP_K_FINAL, TOP_K_RETRIEVAL
from index import get_index
from schemas import Document, Ticket


def retrieve(ticket: Ticket, indexes: dict) -> list[Document]:
    if not ticket.product or ticket.product not in indexes:
        return []
    bm25, docs = get_index(indexes, ticket.product)
    results = bm25.search(ticket.text, TOP_K_RETRIEVAL)
    if not results:
        return []
    best = results[0][1]
    retrieved: list[Document] = []
    for idx, score in results[:TOP_K_FINAL]:
        doc = docs[idx]
        retrieved.append(
            Document(
                text=doc.text,
                product=doc.product,
                source_file=doc.source_file,
                chunk_id=doc.chunk_id,
                product_area=doc.product_area,
                score=score / best if best else 0.0,
            )
        )
    return retrieved

