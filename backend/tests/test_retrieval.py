
from unittest.mock import patch

import pytest

from app.services.retrieval_service import retrieve_chunks, build_context


@patch("app.services.retrieval_service.get_document_sources")
def test_retrieve_chunks_no_documents(mock_sources):
    mock_sources.return_value = []

    result = retrieve_chunks("What is machine learning?")

    assert result == []


@patch("app.services.retrieval_service.get_document_sources")
def test_retrieve_chunks_empty_query(mock_sources):
    with pytest.raises(ValueError, match="Query cannot be empty"):
        retrieve_chunks("   ")

    mock_sources.assert_not_called()


@pytest.mark.parametrize(
    "kwargs",
    [
        {"top_k": 0},
        {"top_k": -1},
        {"per_document_limit": 0},
        {"per_document_limit": -1},
    ],
)
def test_retrieve_chunks_invalid_limits(kwargs):
    with pytest.raises(ValueError, match="Retrieval limits must be positive"):
        retrieve_chunks("What is AI?", **kwargs)


@patch("app.services.retrieval_service.get_document_sources")
def test_retrieve_chunks_invalid_source(mock_sources):
    mock_sources.return_value = ["sample.pdf"]

    with pytest.raises(ValueError, match="Document not found"):
        retrieve_chunks(
            query="What is AI?",
            source="missing.pdf"
        )


@patch("app.services.retrieval_service.search_chunks")
@patch("app.services.retrieval_service.generate_embeddings")
@patch("app.services.retrieval_service.expand_query_for_document")
@patch("app.services.retrieval_service.get_document_chunks")
@patch("app.services.retrieval_service.get_document_sources")
def test_retrieve_chunks_success(
    mock_sources,
    mock_document_chunks,
    mock_expand_query,
    mock_embeddings,
    mock_search
):
    mock_sources.return_value = ["sample.pdf"]

    mock_document_chunks.return_value = [
        {"text": "Representative document content"}
    ]

    mock_expand_query.return_value = [
        "Explain artificial intelligence"
    ]

    mock_embeddings.return_value = [[0.1, 0.2, 0.3]]

    mock_search.return_value = {
        "documents": [[
            "Relevant AI content",
            "Less relevant AI content",
            "Unrelated content"
        ]],
        "metadatas": [[
            {
                "source": "sample.pdf",
                "page": 1,
                "chunk_index": 0
            },
            {
                "source": "sample.pdf",
                "page": 2,
                "chunk_index": 1
            },
            {
                "source": "sample.pdf",
                "page": 3,
                "chunk_index": 2
            }
        ]],
        "distances": [[0.20, 0.40, 0.85]]
    }

    result = retrieve_chunks(
        query="What is AI?",
        max_distance=0.70
    )

    assert len(result) == 2
    assert result[0]["text"] == "Relevant AI content"
    assert result[1]["text"] == "Less relevant AI content"
    assert all(chunk["distance"] <= 0.70 for chunk in result)

    # Original query and expanded query are both searched.
    assert mock_search.call_count == 2


@patch("app.services.retrieval_service.search_chunks")
@patch("app.services.retrieval_service.generate_embeddings")
@patch("app.services.retrieval_service.expand_query_for_document")
@patch("app.services.retrieval_service.get_document_chunks")
@patch("app.services.retrieval_service.get_document_sources")
def test_retrieve_chunks_removes_duplicate_chunks(
    mock_sources,
    mock_document_chunks,
    mock_expand_query,
    mock_embeddings,
    mock_search
):
    mock_sources.return_value = ["sample.pdf"]
    mock_document_chunks.return_value = []
    mock_expand_query.return_value = ["expanded query"]
    mock_embeddings.return_value = [[0.1, 0.2, 0.3]]

    metadata = {
        "source": "sample.pdf",
        "page": 1,
        "chunk_index": 0
    }

    mock_search.side_effect = [
        {
            "documents": [["Same chunk"]],
            "metadatas": [[metadata]],
            "distances": [[0.40]]
        },
        {
            "documents": [["Same chunk"]],
            "metadatas": [[metadata]],
            "distances": [[0.20]]
        }
    ]

    result = retrieve_chunks("What is AI?")

    assert len(result) == 1
    assert result[0]["distance"] == 0.20


@patch("app.services.retrieval_service.search_chunks")
@patch("app.services.retrieval_service.generate_embeddings")
@patch("app.services.retrieval_service.expand_query_for_document")
@patch("app.services.retrieval_service.get_document_chunks")
@patch("app.services.retrieval_service.get_document_sources")
def test_retrieve_chunks_respects_per_document_limit(
    mock_sources,
    mock_document_chunks,
    mock_expand_query,
    mock_embeddings,
    mock_search
):
    mock_sources.return_value = ["sample.pdf"]
    mock_document_chunks.return_value = []
    mock_expand_query.return_value = []
    mock_embeddings.return_value = [[0.1, 0.2, 0.3]]

    mock_search.return_value = {
        "documents": [[
            "Chunk 1",
            "Chunk 2",
            "Chunk 3"
        ]],
        "metadatas": [[
            {"source": "sample.pdf", "page": 1, "chunk_index": 0},
            {"source": "sample.pdf", "page": 2, "chunk_index": 1},
            {"source": "sample.pdf", "page": 3, "chunk_index": 2}
        ]],
        "distances": [[0.10, 0.20, 0.30]]
    }

    result = retrieve_chunks(
        query="What is AI?",
        per_document_limit=2
    )

    assert len(result) == 2
    assert [chunk["text"] for chunk in result] == [
        "Chunk 1",
        "Chunk 2"
    ]


def test_build_context_with_chunks():
    chunks = [
        {
            "citation_id": "S1",
            "source": "sample.pdf",
            "page": 2,
            "text": "Artificial intelligence is a field of computer science."
        }
    ]

    context = build_context(chunks)

    assert "Citation ID: S1" in context
    assert "Source: sample.pdf" in context
    assert "Page: 2" in context
    assert "Artificial intelligence" in context


def test_build_context_with_empty_chunks():
    assert build_context([]) == ""
