
from unittest.mock import patch

from app.services.ingestion_service import ingest_pdf


def test_ingest_pdf_success(tmp_path):
    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"fake pdf content")

    mock_pages = [
        {
            "page": 1,
            "text": "Artificial intelligence supports research."
        },
        {
            "page": 2,
            "text": "Semantic search retrieves relevant passages."
        }
    ]

    mock_chunks = [
        {
            "text": "Artificial intelligence supports research.",
            "page": 1,
            "chunk_index": 0
        },
        {
            "text": "Semantic search retrieves relevant passages.",
            "page": 2,
            "chunk_index": 0
        }
    ]

    mock_embeddings = [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]

    with (
        patch(
            "app.services.ingestion_service.extract_text_from_pdf",
            return_value=mock_pages
        ) as mock_extract,
        patch(
            "app.services.ingestion_service.create_chunks",
            side_effect=[[mock_chunks[0]], [mock_chunks[1]]]
        ),
        patch(
            "app.services.ingestion_service.generate_embeddings",
            return_value=mock_embeddings
        ),
        patch(
            "app.services.ingestion_service.find_document_by_hash",
            return_value=None
        ),
        patch(
            "app.services.ingestion_service.store_chunks",
            return_value=2
        ) as mock_store
    ):
        result = ingest_pdf(str(pdf_path))

    assert result["filename"] == "sample.pdf"
    assert result["pages_processed"] == 2
    assert result["chunks_created"] == 2
    assert result["chunks_stored"] == 2

    mock_extract.assert_called_once()
    mock_store.assert_called_once()


def test_ingest_pdf_file_not_found():
    import pytest

    with pytest.raises(FileNotFoundError):
        ingest_pdf("nonexistent.pdf")


def test_ingest_pdf_duplicate(tmp_path):
    import pytest

    from app.services.ingestion_service import DuplicateDocumentError

    pdf_path = tmp_path / "duplicate.pdf"
    pdf_path.write_bytes(b"fake pdf content")

    with patch(
        "app.services.ingestion_service.find_document_by_hash",
        return_value="existing_document.pdf"
    ):
        with pytest.raises(DuplicateDocumentError):
            ingest_pdf(str(pdf_path))
