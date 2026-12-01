
from app.services.chunking_service import create_chunks


def test_create_chunks():
    text = (
        "Artificial intelligence helps computers learn. "
        "Machine learning identifies patterns in data. "
        "Deep learning uses neural networks for complex tasks."
    )

    chunks = create_chunks(
        text=text,
        page_number=1,
        chunk_size=5,
        overlap=2
    )

    assert len(chunks) > 0
    assert all(chunk["text"].strip() for chunk in chunks)
    assert all(chunk["page"] == 1 for chunk in chunks)

    # Chunk indexes should be sequential.
    assert [chunk["chunk_index"] for chunk in chunks] == list(
        range(len(chunks))
    )
