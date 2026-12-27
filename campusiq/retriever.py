"""Lightweight lexical retrieval requiring no external embedding model."""
from collections import Counter
import re

from .chunker import Chunk

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "how", "in", "is", "it", "of", "on", "or", "that", "the", "this",
    "to", "was", "what", "when", "where", "which", "who", "why", "with",
}


def _tokens(text: str) -> list[str]:
    return [
        token for token in re.findall(r"[a-z0-9]+", text.lower())
        if len(token) > 1 and token not in _STOPWORDS
    ]


def retrieve(query: str, chunks: list[Chunk], top_k: int = 4) -> list[tuple[Chunk, float]]:
    """Rank chunks by query-term coverage, capped to a 0–1 score.

    This is intentionally transparent lexical matching, not semantic search.
    Scores are retrieval heuristics and must be calibrated against the benchmark.
    """
    if top_k <= 0:
        return []
    query_terms = set(_tokens(query))
    if not query_terms:
        return []
    scored = []
    for chunk in chunks:
        counts = Counter(_tokens(chunk.text))
        matched = sum(1 for term in query_terms if counts[term] > 0)
        if matched:
            score = matched / len(query_terms)
            scored.append((chunk, round(score, 6)))
    return sorted(scored, key=lambda item: item[1], reverse=True)[:top_k]
