"""In-memory document chunk store for the assignment prototype."""
from pathlib import Path
from .pdf_loader import load_pdf
from .chunker import chunk_pages, Chunk


def load_directory(directory: str | Path) -> list[Chunk]:
    root = Path(directory)
    pages = []
    for pdf in sorted(root.glob("*.pdf")):
        pages.extend(load_pdf(pdf))
    return chunk_pages(pages)
