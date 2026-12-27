from campusiq.chunker import Chunk
from campusiq.retriever import retrieve


def test_retrieval_ranks_matching_chunk():
    chunks = [Chunk("a.pdf", 1, "admission application deadline"), Chunk("b.pdf", 2, "campus transport routes")]
    hits = retrieve("admission deadline", chunks)
    assert hits and hits[0][0].source == "a.pdf"


def test_empty_query_returns_no_hits():
    assert retrieve("???", [Chunk("a.pdf", 1, "some text")]) == []


def test_stopwords_do_not_create_false_matches():
    chunks = [Chunk("a.pdf", 1, "the university is located in Pune")]
    assert retrieve("what is the", chunks) == []


def test_top_k_must_be_positive():
    assert retrieve("admission", [Chunk("a.pdf", 1, "admission deadline")], top_k=0) == []
