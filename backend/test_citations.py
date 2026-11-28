
from app.services.rag_service import validate_citations


chunks = [
    {
        "citation_id": "S1",
        "source": "sample.pdf",
        "page": 2,
        "chunk_index": 7,
        "text": "Semantic search uses vector embeddings."
    },
    {
        "citation_id": "S2",
        "source": "sample2.pdf",
        "page": 1,
        "chunk_index": 0,
        "text": "Solar PV panels convert sunlight into electricity."
    }
]


def test_valid_citations():
    answer = (
        "Semantic search uses embeddings [S1]. "
        "Solar panels convert sunlight into electricity [S2]."
    )

    formatted, sources = validate_citations(answer, chunks)

    assert "[S1]" not in formatted
    assert "[S2]" not in formatted
    assert "(sample.pdf, p. 2)" in formatted
    assert "(sample2.pdf, p. 1)" in formatted
    assert len(sources) == 2


def test_invalid_citation():
    answer = "Semantic search uses embeddings [S99]."

    formatted, sources = validate_citations(answer, chunks)

    assert "[S99]" not in formatted
    assert len(sources) == 0


def test_repeated_citation():
    answer = "Semantic search uses embeddings [S1]. It finds relevant content [S1]."

    formatted, sources = validate_citations(answer, chunks)

    assert formatted.count("(sample.pdf, p. 2)") == 2
    assert len(sources) == 1


if __name__ == "__main__":
    test_valid_citations()
    test_invalid_citation()
    test_repeated_citation()

    print("All citation tests passed!")
