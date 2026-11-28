
from pathlib import Path

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import create_chunks
from app.services.embedding_service import generate_embeddings
from app.services.vector_service import store_chunks


def ingest_pdf(file_path: str):
    pdf_path = Path(file_path)

    if not pdf_path.exists() or not pdf_path.is_file():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # 1. Extract text page by page
    pages = extract_text_from_pdf(str(pdf_path))

    if not pages:
        raise ValueError("No extractable text found in PDF")

    # 2. Create chunks while preserving page metadata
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

    # 3. Generate embeddings
    texts = [chunk["text"] for chunk in all_chunks]
    embeddings = generate_embeddings(texts)

    # 4. Store chunks and embeddings
    stored_count = store_chunks(
        chunks=all_chunks,
        embeddings=embeddings,
        source=pdf_path.name
    )

    return {
        "filename": pdf_path.name,
        "pages_processed": len(pages),
        "chunks_created": len(all_chunks),
        "chunks_stored": stored_count
    }
