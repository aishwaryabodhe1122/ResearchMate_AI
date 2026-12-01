# The endpoint will:
# 1. Receive a question.
# 2. Generate its embedding.
# 3. Search ChromaDB.
# 4. Build the context.
# 5. Call the LLM.
# 6. Return the answer and source references.

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.rag_service import answer_question

router = APIRouter()


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Question about the uploaded documents"
    )

    filename: str | None = Field(
        default=None,
        description="Optional document filename to restrict retrieval"
    )


@router.post("/chat")
def chat(request: ChatRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        result = answer_question(
            question=question,
            filename=request.filename
        )
        return result

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail="Unable to process your question"
        ) from error