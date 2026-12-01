
from app.services.rag_service import (
    normalize_model_citations,
    validate_citations
)

chunks = [
    {
        "citation_id": "S1",
        "source": "sample.pdf",
        "page": 1,
        "chunk_index": 0,
        "text": "Embeddings represent text as numerical vectors."
    },
    {
        "citation_id": "S2",
        "source": "757f50f686b84c4e85edc7eef7921826_sample2.pdf",
        "page": 2,
        "chunk_index": 0,
        "text": "Hydropower has advantages and limitations."
    }
]

test_cases = [
    {
        "name": "Clean filename citation",
        "answer": "Embeddings are numerical vectors (sample.pdf, p. 1).",
        "expected": "Embeddings are numerical vectors [S1]."
    },
    {
        "name": "UUID-prefixed filename citation",
        "answer": "Hydropower has limitations (757f50f686b84c4e85edc7eef7921826_sample2.pdf, p. 2).",
        "expected": "Hydropower has limitations [S2]."
    },
    {
        "name": "Invalid page citation",
        "answer": "Unknown information (sample.pdf, p. 99).",
        "expected": "Unknown information ."
    },
    {
        "name": "Already valid citation ID",
        "answer": "Embeddings are numerical vectors [S1].",
        "expected": "Embeddings are numerical vectors [S1]."
    }
]

for test in test_cases:
    normalized = normalize_model_citations(
        answer=test["answer"],
        chunks=chunks
    )

    passed = normalized == test["expected"]

    print(f"\n{test['name']}: {'PASS' if passed else 'FAIL'}")

    if not passed:
        print("Expected:", test["expected"])
        print("Actual:  ", normalized)

    if passed:
        formatted, sources = validate_citations(
            answer=normalized,
            chunks=chunks
        )

        print("Formatted:", formatted)
        print("Sources:", sources)
