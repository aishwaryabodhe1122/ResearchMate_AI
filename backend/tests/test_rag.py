
import pytest
from unittest.mock import patch

from app.services.rag_service import (
    normalize_model_citations,
    validate_citations,
    answer_question
)


@pytest.fixture
def sample_chunks():
    return [
        {
            "citation_id": "S1",
            "source": "sample.pdf",
            "page": 2,
            "chunk_index": 0,
            "text": "Artificial intelligence is a field of computer science."
        },
        {
            "citation_id": "S2",
            "source": "sample2.pdf",
            "page": 3,
            "chunk_index": 1,
            "text": "Hydropower generates electricity using moving water."
        }
    ]


# -----------------------------------------
# Citation normalization tests
# -----------------------------------------

def test_normalize_valid_filename_citation(sample_chunks):
    answer = "AI is a branch of computer science (sample.pdf, p. 2)."

    result = normalize_model_citations(answer, sample_chunks)

    assert result == "AI is a branch of computer science [S1]."


def test_normalize_uuid_prefixed_filename(sample_chunks):
    chunks = [
        {
            **sample_chunks[0],
            "source": "a" * 32 + "_sample.pdf"
        }
    ]

    answer = "AI is discussed (sample.pdf, p. 2)."

    result = normalize_model_citations(answer, chunks)

    assert "[S1]" in result


def test_normalize_invalid_filename_citation(sample_chunks):
    answer = "AI is discussed (unknown.pdf, p. 2)."

    result = normalize_model_citations(answer, sample_chunks)

    assert result == "AI is discussed."


def test_normalize_invalid_page_citation(sample_chunks):
    answer = "AI is discussed (sample.pdf, p. 99)."

    result = normalize_model_citations(answer, sample_chunks)

    assert result == "AI is discussed."


# -----------------------------------------
# Citation validation tests
# -----------------------------------------

def test_validate_valid_citation(sample_chunks):
    answer = "AI is a field of computer science [S1]."

    formatted_answer, sources = validate_citations(
        answer,
        sample_chunks
    )

    assert formatted_answer == (
        "AI is a field of computer science (sample.pdf, p. 2)."
    )

    assert sources == [
        {
            "filename": "sample.pdf",
            "page": 2,
            "chunk_index": 0
        }
    ]


def test_validate_invalid_citation(sample_chunks):
    answer = "AI is useful [S99]."

    formatted_answer, sources = validate_citations(
        answer,
        sample_chunks
    )

    assert formatted_answer == "AI is useful."
    assert sources == []


def test_validate_repeated_citation(sample_chunks):
    answer = "AI is useful [S1]. It has many applications [S1]."

    formatted_answer, sources = validate_citations(
        answer,
        sample_chunks
    )

    assert formatted_answer.count("(sample.pdf, p. 2)") == 2
    assert len(sources) == 1


def test_validate_multiple_citations(sample_chunks):
    answer = "AI is discussed [S1]. Hydropower is discussed [S2]."

    formatted_answer, sources = validate_citations(
        answer,
        sample_chunks
    )

    assert "(sample.pdf, p. 2)" in formatted_answer
    assert "(sample2.pdf, p. 3)" in formatted_answer
    assert len(sources) == 2


# -----------------------------------------
# RAG orchestration tests
# -----------------------------------------

@patch("app.services.rag_service.generate_answer")
@patch("app.services.rag_service.build_context")
@patch("app.services.rag_service.retrieve_chunks")
def test_answer_question_success(
    mock_retrieve,
    mock_context,
    mock_generate,
    sample_chunks
):
    mock_retrieve.return_value = [
        {key: value for key, value in chunk.items() if key != "citation_id"}
        for chunk in sample_chunks
    ]

    mock_context.return_value = "Retrieved document context"

    mock_generate.return_value = (
        "AI is a field of computer science [S1]. "
        "Hydropower uses moving water [S2]."
    )

    result = answer_question("Explain these technologies")

    # Verify retrieval configuration.
    mock_retrieve.assert_called_once_with(
        query="Explain these technologies",
        top_k=10,
        max_distance=0.70,
        per_document_limit=3,
        source=None
    )

    # Verify context is passed to the LLM.
    mock_context.assert_called_once()

    mock_generate.assert_called_once_with(
        question="Explain these technologies",
        context="Retrieved document context"
    )

    assert result["question"] == "Explain these technologies"
    assert "(sample.pdf, p. 2)" in result["answer"]
    assert "(sample2.pdf, p. 3)" in result["answer"]
    assert len(result["sources"]) == 2


@patch("app.services.rag_service.generate_answer")
@patch("app.services.rag_service.build_context")
@patch("app.services.rag_service.retrieve_chunks")
def test_answer_question_with_document_filter(
    mock_retrieve,
    mock_context,
    mock_generate
):
    mock_retrieve.return_value = []
    mock_context.return_value = ""
    mock_generate.return_value = "I couldn't find relevant information."

    result = answer_question(
        question="Explain hydropower",
        filename="sample2.pdf"
    )

    mock_retrieve.assert_called_once_with(
        query="Explain hydropower",
        top_k=10,
        max_distance=0.70,
        per_document_limit=3,
        source="sample2.pdf"
    )

    assert result["sources"] == []
    assert result["answer"] == "I couldn't find relevant information."


@patch("app.services.rag_service.generate_answer")
@patch("app.services.rag_service.build_context")
@patch("app.services.rag_service.retrieve_chunks")
def test_answer_question_with_no_retrieved_chunks(
    mock_retrieve,
    mock_context,
    mock_generate
):
    mock_retrieve.return_value = []
    mock_context.return_value = ""
    mock_generate.return_value = "I don't have enough information."

    result = answer_question("What is quantum computing?")

    mock_context.assert_called_once_with([])
    mock_generate.assert_called_once_with(
        question="What is quantum computing?",
        context=""
    )

    assert result["sources"] == []
    assert result["answer"] == "I don't have enough information."
