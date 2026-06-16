from __future__ import annotations

import math
import re
from collections import Counter, defaultdict

from schemas import Document

TOKEN_RE = re.compile(r"[a-z0-9']+")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


class SimpleBM25:
    def __init__(self, docs: list[Document]) -> None:
        self.docs = docs
        self.doc_terms = [Counter(tokenize(doc.text)) for doc in docs]
        self.lengths = [sum(terms.values()) for terms in self.doc_terms]
        self.avgdl = sum(self.lengths) / max(1, len(self.lengths))
        df: defaultdict[str, int] = defaultdict(int)
        for terms in self.doc_terms:
            for term in terms:
                df[term] += 1
        n = max(1, len(docs))
        self.idf = {term: math.log(1 + (n - freq + 0.5) / (freq + 0.5)) for term, freq in df.items()}

    def search(self, query: str, top_k: int) -> list[tuple[int, float]]:
        q_terms = tokenize(query)
        if not q_terms:
            return []
        scores: list[tuple[int, float]] = []
        for idx, terms in enumerate(self.doc_terms):
            score = 0.0
            dl = self.lengths[idx] or 1
            for term in q_terms:
                tf = terms.get(term, 0)
                if not tf:
                    continue
                idf = self.idf.get(term, 0.0)
                denom = tf + 1.5 * (1 - 0.75 + 0.75 * dl / max(1.0, self.avgdl))
                score += idf * (tf * 2.5) / denom
            if score > 0:
                scores.append((idx, score))
        scores.sort(key=lambda item: item[1], reverse=True)
        return scores[:top_k]


def build_indexes(corpus: list[Document]) -> dict[str, tuple[SimpleBM25, list[Document]]]:
    by_product: defaultdict[str, list[Document]] = defaultdict(list)
    for doc in corpus:
        by_product[doc.product].append(doc)
    return {product: (SimpleBM25(docs), docs) for product, docs in by_product.items()}


def get_index(indexes: dict[str, tuple[SimpleBM25, list[Document]]], product: str) -> tuple[SimpleBM25, list[Document]]:
    return indexes[product]

