"""Split page text into overlapping chunks without losing citation metadata."""
from dataclasses import dataclass
from .pdf_loader import Page


@dataclass(frozen=True)
class Chunk:
    source: str
    page_number: int
    text: str


def chunk_pages(pages: list[Page], chunk_size: int = 900, overlap: int = 120) -> list[Chunk]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > overlap >= 0.")
    chunks: list[Chunk] = []
    step = chunk_size - overlap
    for page in pages:
        text = " ".join(page.text.split())
        for start in range(0, len(text), step):
            part = text[start:start + chunk_size].strip()
            if part:
                chunks.append(Chunk(page.source, page.page_number, part))
            if start + chunk_size >= len(text):
                break
    return chunks
