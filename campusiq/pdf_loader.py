"""Extract PDF text while retaining one-based source page numbers."""
from dataclasses import dataclass
from pathlib import Path
import fitz


@dataclass(frozen=True)
class Page:
    source: str
    page_number: int
    text: str


def load_pdf(path: str | Path) -> list[Page]:
    pdf_path = Path(path)
    pages: list[Page] = []
    with fitz.open(pdf_path) as document:
        for index, page in enumerate(document):
            text = page.get_text("text").strip()
            if text:
                pages.append(Page(pdf_path.name, index + 1, text))
    return pages
