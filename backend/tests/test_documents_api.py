
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api import documents as documents_api
from app.services.ingestion_service import DuplicateDocumentError


client = TestClient(app)


@pytest.fixture
def temporary_data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(documents_api, "DATA_DIR", tmp_path)
    return tmp_path


# -----------------------------------------
# GET /api/documents
# -----------------------------------------

@patch("app.api.documents.get_document_stats")
def test_list_documents_success(mock_stats):
    mock_stats.return_value = [
        {
            "filename": "sample.pdf",
            "total_pages": 3,
            "total_chunks": 3
        },
        {
            "filename": "sample2.pdf",
            "total_pages": 2,
            "total_chunks": 2
        }
    ]

    response = client.get("/api/documents")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 2
    assert len(response.json()["documents"]) == 2


@patch("app.api.documents.get_document_stats")
def test_list_documents_empty(mock_stats):
    mock_stats.return_value = []

    response = client.get("/api/documents")

    assert response.status_code == 200
    assert response.json() == {
        "total_documents": 0,
        "documents": []
    }


@patch("app.api.documents.get_document_stats")
def test_list_documents_internal_error(mock_stats):
    mock_stats.side_effect = Exception("Database unavailable")

    response = client.get("/api/documents")

    assert response.status_code == 500
    assert response.json()["detail"] == "Unable to retrieve documents"


# -----------------------------------------
# POST /api/documents/upload
# -----------------------------------------

@patch("app.api.documents.ingest_pdf")
def test_upload_document_success(
    mock_ingest,
    temporary_data_dir,
    monkeypatch
):
    mock_ingest.return_value = {
        "filename": "test.pdf",
        "pages_processed": 2,
        "chunks_created": 4,
        "chunks_stored": 4
    }

    monkeypatch.setattr(
        documents_api,
        "uuid4",
        lambda: SimpleNamespace(hex="a" * 32)
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "test.pdf",
                b"%PDF-1.4 test document content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Document uploaded and processed successfully"
    assert data["filename"] == "test.pdf"
    assert data["pages_processed"] == 2

    expected_file = temporary_data_dir / (
        "a" * 32 + "_test.pdf"
    )

    assert expected_file.exists()
    mock_ingest.assert_called_once_with(str(expected_file))


def test_upload_document_invalid_extension(temporary_data_dir):
    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "notes.txt",
                b"Some text",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are supported"


def test_upload_document_invalid_pdf_header(temporary_data_dir):
    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "invalid.pdf",
                b"This is not a PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid PDF file"


@patch("app.api.documents.ingest_pdf")
def test_upload_document_duplicate(
    mock_ingest,
    temporary_data_dir,
    monkeypatch
):
    mock_ingest.side_effect = DuplicateDocumentError(
        "Document already exists"
    )

    monkeypatch.setattr(
        documents_api,
        "uuid4",
        lambda: SimpleNamespace(hex="b" * 32)
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "duplicate.pdf",
                b"%PDF-1.4 duplicate document",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Document already exists"

    # Failed duplicate upload should clean up the temporary file.
    uploaded_file = temporary_data_dir / (
        "b" * 32 + "_duplicate.pdf"
    )

    assert not uploaded_file.exists()


@patch("app.api.documents.ingest_pdf")
def test_upload_document_processing_error(
    mock_ingest,
    temporary_data_dir,
    monkeypatch
):
    mock_ingest.side_effect = Exception("Processing failed")

    monkeypatch.setattr(
        documents_api,
        "uuid4",
        lambda: SimpleNamespace(hex="c" * 32)
    )

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "failed.pdf",
                b"%PDF-1.4 test document",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Unable to process the uploaded document"

    uploaded_file = temporary_data_dir / (
        "c" * 32 + "_failed.pdf"
    )

    assert not uploaded_file.exists()


# -----------------------------------------
# DELETE /api/documents/{filename}
# -----------------------------------------

@patch("app.api.documents.delete_document")
def test_delete_document_success(
    mock_delete,
    temporary_data_dir
):
    mock_delete.return_value = {
        "filename": "sample.pdf",
        "deleted_chunks": 3,
        "message": "Document deleted successfully"
    }

    response = client.delete(
        "/api/documents/sample.pdf"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "sample.pdf"
    assert data["deleted_chunks"] == 3

    mock_delete.assert_called_once_with(
        str(temporary_data_dir / "sample.pdf")
    )


@patch("app.api.documents.delete_document")
def test_delete_document_not_found(mock_delete):
    mock_delete.side_effect = FileNotFoundError(
        "Document not found"
    )

    response = client.delete(
        "/api/documents/missing.pdf"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found"


@patch("app.api.documents.delete_document")
def test_delete_document_runtime_error(mock_delete):
    mock_delete.side_effect = RuntimeError(
        "Vector database deletion failed"
    )

    response = client.delete(
        "/api/documents/sample.pdf"
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Vector database deletion failed"

@patch("app.api.documents.ingest_pdf")
def test_upload_rejects_file_larger_than_20_mb(
    mock_ingest,
    temporary_data_dir
):
    oversized_content = b"%PDF-" + b"A" * (20 * 1024 * 1024)

    response = client.post(
        "/api/documents/upload",
        files={
            "file": (
                "large.pdf",
                oversized_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413
    assert response.json()["detail"] == (
        "PDF file size cannot exceed 20 MB"
    )

    mock_ingest.assert_not_called()  