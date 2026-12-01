
from pathlib import Path
from uuid import uuid4
import shutil

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.services.ingestion_service import (
    ingest_pdf,
    DuplicateDocumentError,
    delete_document
)
from app.services.vector_service import get_document_stats

router = APIRouter()

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
MAX_UPLOAD_SIZE = 20 * 1024 * 1024  # 20 MB


@router.post("/documents/upload")
def upload_document(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    if Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_header = file.file.read(5)
    file.file.seek(0)

    if file_header != b"%PDF-":
        raise HTTPException(status_code=400, detail="Invalid PDF file")

        # Check uploaded file size.
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="PDF file size cannot exceed 20 MB"
        )

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    filename = f"{uuid4().hex}_{Path(file.filename).name}"
    destination = DATA_DIR / filename
    upload_succeeded = False

    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        result = ingest_pdf(str(destination))
        upload_succeeded = True

        return {
            "message": "Document uploaded and processed successfully",
            **result
        }

    except DuplicateDocumentError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the uploaded document"
        ) from error

    finally:
        if not upload_succeeded and destination.exists():
            destination.unlink()


@router.get("/documents")
def list_documents():
    try:
        documents = get_document_stats()

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve documents"
        ) from error


@router.delete("/documents/{filename}")
def remove_document(filename: str):
    try:
        # Prevent path traversal and accept only a filename.
        if Path(filename).name != filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid document filename"
            )

        file_path = DATA_DIR / filename

        result = delete_document(str(file_path))

        return result

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to delete document"
        ) from error
