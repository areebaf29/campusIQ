from campusiq.chunker import Chunk
from campusiq.retriever import retrieve


def test_retrieval_ranks_matching_chunk():
    chunks = [Chunk("a.pdf", 1, "admission application deadline"), Chunk("b.pdf", 2, "campus transport routes")]
    hits = retrieve("admission deadline", chunks)
    assert hits and hits[0][0].source == "a.pdf"


def test_empty_query_returns_no_hits():
    assert retrieve("???", [Chunk("a.pdf", 1, "some text")]) == []


def test_stopwords_do_not_create_false_matches():
    chunks = [
        Chunk("a.pdf", 1, "The university has a campus."),
        Chunk("b.pdf", 2, "Scholarship applications close in June."),
    ]
    hits = retrieve("what is the scholarship deadline", chunks)
    assert hits
    assert hits[0][0].source == "b.pdf"


def test_non_positive_top_k_returns_no_hits():
    assert retrieve("admission deadline", [Chunk("a.pdf", 1, "admission deadline")], top_k=0) == []
