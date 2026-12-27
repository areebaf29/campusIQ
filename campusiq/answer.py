"""Evidence-gated answer generation with validated source-page references.

Citation validation checks provenance (the cited page was retrieved), not semantic
entailment. The UI therefore exposes the supporting excerpts for human verification.
"""
import re

from .chunker import Chunk
from .retriever import retrieve
from .ollama_client import generate

ABSTENTION = "I could not find sufficient evidence in the available documents to answer this question."
_CITATION_RE = re.compile(r"\[(S\d+)\]")
_SENTENCE_RE = re.compile(r"[^.!?]+[.!?]?(?:\s|$)")


def answer_question(
    query: str,
    chunks: list[Chunk],
    min_score: float = 0.12,
    model: str = "campusiq",
) -> dict:
    """Answer only when retrieval passes the gate and output cites retrieved evidence."""
    hits = retrieve(query, chunks)
    if not hits or hits[0][1] < min_score:
        return {"answer": ABSTENTION, "citations": [], "evidence": [], "abstained": True}

    evidence = []
    allowed = {}
    for index, (chunk, score) in enumerate(hits, start=1):
        source_id = f"S{index}"
        allowed[source_id] = (chunk, score)
        evidence.append(f"[{source_id}] {chunk.source}, page {chunk.page_number}\n{chunk.text}")

    prompt = (
        "Answer only from the retrieved evidence below. Every factual sentence must end "
        "with one or more exact evidence IDs immediately before its ending punctuation, e.g. 'Applications open in June [S1].' Do not invent IDs. "
        f"If the evidence does not answer the question, reply exactly: {ABSTENTION}\n\n"
        "RETRIEVED EVIDENCE:\n" + "\n\n".join(evidence)
        + f"\n\nQUESTION: {query}\nANSWER:"
    )
    generated = generate(prompt, model=model).strip()
    if not generated or ABSTENTION.lower() in generated.lower():
        return {"answer": ABSTENTION, "citations": [], "evidence": [], "abstained": True}

    cited_ids = list(dict.fromkeys(_CITATION_RE.findall(generated)))
    # Fail closed on missing citations, unknown IDs, or any citation-like token
    # that does not match the allowed [S<number>] form.
    citation_like = re.findall(r"\[[^\]]+\]", generated)
    if (
        not cited_ids
        or any(token not in {f"[{item}]" for item in allowed} for token in citation_like)
        or any(item not in allowed for item in cited_ids)
    ):
        return {"answer": ABSTENTION, "citations": [], "evidence": [], "abstained": True}

    # Require every sentence to carry a validated evidence ID.
    sentences = [part.strip() for part in _SENTENCE_RE.findall(generated) if part.strip()]
    if any(not _CITATION_RE.search(sentence) for sentence in sentences):
        return {"answer": ABSTENTION, "citations": [], "evidence": [], "abstained": True}

    citations = []
    excerpts = []
    for source_id in cited_ids:
        chunk, score = allowed[source_id]
        citations.append({
            "source": chunk.source,
            "page": chunk.page_number,
            "score": round(score, 4),
            "evidence_id": source_id,
        })
        excerpts.append({
            "evidence_id": source_id,
            "source": chunk.source,
            "page": chunk.page_number,
            "text": chunk.text,
        })
    return {
        "answer": generated,
        "citations": citations,
        "evidence": excerpts,
        "abstained": False,
    }
