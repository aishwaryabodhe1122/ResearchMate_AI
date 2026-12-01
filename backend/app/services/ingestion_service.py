
import hashlib
from pathlib import Path

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import create_chunks
from app.services.embedding_service import generate_embeddings
from app.services.vector_service import (
    store_chunks,
    find_document_by_hash,
    delete_document_chunks
)


def calculate_file_hash(file_path: Path) -> str:
    """
    Calculate the SHA-256 fingerprint of a file.

    Reads the file in blocks to avoid loading the entire PDF
    into memory at once.
    """

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(block)

    return sha256.hexdigest()

class DuplicateDocumentError(Exception):
    """Raised when an identical document already exists."""
    pass

def ingest_pdf(file_path: str):
    pdf_path = Path(file_path)

    if not pdf_path.exists() or not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # 1. Calculate the file fingerprint.
    file_hash = calculate_file_hash(pdf_path)

    # 2. Check whether identical content already exists.
    existing_filename = find_document_by_hash(file_hash)

    if existing_filename:
        raise DuplicateDocumentError(
            f"This PDF has already been uploaded as: {existing_filename}"
        )

    # 3. Extract PDF text.
    pages = extract_text_from_pdf(str(pdf_path))

    if not pages:
        raise ValueError("No extractable text found in PDF")

    # 4. Create chunks.
    all_chunks = []

    for page in pages:
        chunks = create_chunks(
            text=page["text"],
            page_number=page["page"],
            chunk_size=500,
            overlap=75
        )

        all_chunks.extend(chunks)

    if not all_chunks:
        raise ValueError("No chunks were generated")

    # 5. Generate embeddings.
    texts = [chunk["text"] for chunk in all_chunks]
    embeddings = generate_embeddings(texts)

    # 6. Store chunks, embeddings and file fingerprint.
    stored_count = store_chunks(
        chunks=all_chunks,
        embeddings=embeddings,
        source=pdf_path.name,
        file_hash=file_hash
    )

    return {
        "filename": pdf_path.name,
        "pages_processed": len(pages),
        "chunks_created": len(all_chunks),
        "chunks_stored": stored_count
    }

def delete_document(file_path: str) -> dict:
    """
    Delete a document's vector records and stored PDF.

    If vector deletion fails, the PDF is preserved.
    """

    pdf_path = Path(file_path)

    if not pdf_path.exists() or not pdf_path.is_file():
        raise FileNotFoundError(
            f"Document file not found: {pdf_path.name}"
        )

    filename = pdf_path.name

    # Delete vectors first.
    deleted_chunks = delete_document_chunks(filename)

    if deleted_chunks == 0:
        raise ValueError(
            f"No vector records found for document: {filename}"
        )

    try:
        # Delete the original PDF only after vector deletion succeeds.
        pdf_path.unlink()

    except OSError as error:
        raise RuntimeError(
            f"Vector records were deleted, but PDF deletion failed: {filename}"
        ) from error

    return {
        "filename": filename,
        "deleted_chunks": deleted_chunks,
        "message": "Document deleted successfully"
    }