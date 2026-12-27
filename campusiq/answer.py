"""Evidence gating and citation-constrained answer generation."""
from .chunker import Chunk
from .retriever import retrieve
from .ollama_client import generate

ABSTENTION = "I could not find sufficient evidence in the available documents to answer this question."


def answer_question(query: str, chunks: list[Chunk], min_score: float = 0.12, model: str = "campusiq") -> dict:
    hits = retrieve(query, chunks)
    if not hits or hits[0][1] < min_score:
        return {"answer": ABSTENTION, "citations": [], "abstained": True}
    evidence = []
    citations = []
    for chunk, score in hits:
        citation = f"[{chunk.source}, p. {chunk.page_number}]"
        evidence.append(f"{citation}\n{chunk.text}")
        citations.append({"source": chunk.source, "page": chunk.page_number, "score": round(score, 4)})
    prompt = "Answer the question using only RETRIEVED EVIDENCE. Cite every factual claim with the exact source/page labels. If evidence is insufficient, reply exactly with the abstention sentence.\n\nRETRIEVED EVIDENCE:\n" + "\n\n".join(evidence) + f"\n\nQUESTION: {query}\nANSWER:"
    generated = generate(prompt, model=model)
    if ABSTENTION.lower() in generated.lower():
        return {"answer": ABSTENTION, "citations": [], "abstained": True}
    # Citations are surfaced only from retrieved chunks; generated citations are not trusted.
    return {"answer": generated, "citations": citations, "abstained": False}
