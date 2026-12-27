"""Lightweight lexical retrieval requiring no external embedding model."""
from collections import Counter
import re
from .chunker import Chunk


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def retrieve(query: str, chunks: list[Chunk], top_k: int = 4) -> list[tuple[Chunk, float]]:
    query_terms = set(_tokens(query))
    if not query_terms:
        return []
    scored = []
    for chunk in chunks:
        terms = _tokens(chunk.text)
        counts = Counter(terms)
        overlap = sum(counts[t] for t in query_terms)
        score = overlap / max(1, len(query_terms))
        if score > 0:
            scored.append((chunk, min(score, 1.0)))
    return sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]
