from campusiq.pdf_loader import Page
from campusiq.chunker import chunk_pages


def test_chunks_preserve_source_page():
    chunks = chunk_pages([Page("handbook.pdf", 7, "alpha " * 300)], chunk_size=100, overlap=10)
    assert chunks
    assert all(c.source == "handbook.pdf" and c.page_number == 7 for c in chunks)


def test_invalid_overlap_rejected():
    try:
        chunk_pages([], chunk_size=10, overlap=10)
    except ValueError:
        return
    assert False, "Expected ValueError"
