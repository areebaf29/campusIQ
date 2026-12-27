import fitz
from campusiq.pdf_loader import load_pdf


def test_pdf_loader_preserves_one_based_page_number(tmp_path):
    path = tmp_path / "sample.pdf"
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "CampusIQ test content")
    doc.save(path)
    doc.close()
    pages = load_pdf(path)
    assert len(pages) == 1
    assert pages[0].source == "sample.pdf"
    assert pages[0].page_number == 1
    assert "CampusIQ" in pages[0].text
