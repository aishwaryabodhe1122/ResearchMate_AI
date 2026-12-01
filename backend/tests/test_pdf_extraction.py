
import pymupdf

from app.services.pdf_service import extract_text_from_pdf


def test_extract_text_from_pdf(tmp_path):
    pdf_path = tmp_path / "test_document.pdf"

    # Create a temporary two-page PDF.
    document = pymupdf.open()

    page1 = document.new_page()
    page1.insert_text(
        (72, 72),
        "Artificial intelligence improves research workflows."
    )

    page2 = document.new_page()
    page2.insert_text(
        (72, 72),
        "Semantic search retrieves conceptually related information."
    )

    document.save(str(pdf_path))
    document.close()

    pages = extract_text_from_pdf(str(pdf_path))

    assert len(pages) == 2
    assert pages[0]["page"] == 1
    assert pages[1]["page"] == 2

    assert "Artificial intelligence" in pages[0]["text"]
    assert "Semantic search" in pages[1]["text"]
