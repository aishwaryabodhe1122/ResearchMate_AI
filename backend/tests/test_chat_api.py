
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


# -----------------------------------------
# POST /api/chat
# -----------------------------------------

@patch("app.api.chat.answer_question")
def test_chat_success(mock_answer):
    mock_answer.return_value = {
        "question": "What is artificial intelligence?",
        "answer": "Artificial intelligence enables machines to perform tasks (sample.pdf, p. 2).",
        "sources": [
            {
                "filename": "sample.pdf",
                "page": 2,
                "chunk_index": 0
            }
        ]
    }

    response = client.post(
        "/api/chat",
        json={
            "question": "What is artificial intelligence?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == "What is artificial intelligence?"
    assert "Artificial intelligence" in data["answer"]
    assert len(data["sources"]) == 1

    mock_answer.assert_called_once_with(
        question="What is artificial intelligence?",
        filename=None
    )


@patch("app.api.chat.answer_question")
def test_chat_trims_question(mock_answer):
    mock_answer.return_value = {
        "question": "What is AI?",
        "answer": "AI is artificial intelligence.",
        "sources": []
    }

    response = client.post(
        "/api/chat",
        json={"question": "   What is AI?   "}
    )

    assert response.status_code == 200

    mock_answer.assert_called_once_with(
        question="What is AI?",
        filename=None
    )


@patch("app.api.chat.answer_question")
def test_chat_with_document_filter(mock_answer):
    mock_answer.return_value = {
        "question": "Explain hydropower",
        "answer": "Hydropower generates electricity using water.",
        "sources": []
    }

    response = client.post(
        "/api/chat",
        json={
            "question": "Explain hydropower",
            "filename": "sample2.pdf"
        }
    )

    assert response.status_code == 200

    mock_answer.assert_called_once_with(
        question="Explain hydropower",
        filename="sample2.pdf"
    )


def test_chat_empty_question():
    response = client.post(
        "/api/chat",
        json={"question": ""}
    )

    # Pydantic rejects an empty string because min_length=1.
    assert response.status_code == 422


def test_chat_whitespace_question():
    response = client.post(
        "/api/chat",
        json={"question": "   "}
    )

    # The Pydantic minimum length passes, but the endpoint
    # rejects the question after stripping whitespace.
    assert response.status_code == 400
    assert response.json()["detail"] == "Question cannot be empty"


def test_chat_missing_question():
    response = client.post(
        "/api/chat",
        json={}
    )

    assert response.status_code == 422


@patch("app.api.chat.answer_question")
def test_chat_document_not_found(mock_answer):
    mock_answer.side_effect = ValueError("Document not found: missing.pdf")

    response = client.post(
        "/api/chat",
        json={
            "question": "Explain AI",
            "filename": "missing.pdf"
        }
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found: missing.pdf"


@patch("app.api.chat.answer_question")
def test_chat_internal_error(mock_answer):
    mock_answer.side_effect = Exception("Unexpected processing error")

    response = client.post(
        "/api/chat",
        json={"question": "Explain AI"}
    )

    assert response.status_code == 500
    assert response.json()["detail"] == "Unable to process your question"
