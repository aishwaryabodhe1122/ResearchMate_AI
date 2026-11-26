# The endpoint will:
# 1. Receive a question.
# 2. Generate its embedding.
# 3. Search ChromaDB.
# 4. Build the context.
# 5. Call the LLM.
# 6. Return the answer and source references.

from fastapi import APIRouter
from pydantic import BaseModel
from app.services.embedding_service import(generate_embeddings)
from app.services.vector_service import(search_chunks, build_context)
from app.services.llm_service import(generate_answer)

router = APIRouter()

class ChatRequest(BaseModel):
    question: str

@router.post("/chat")
def chat(request: ChatRequest):
    question = request.question

    # 1. Generate question embedding
    query_embedding = generate_embeddings([question])[0]

    # 2. Retrieve relevant chunks
    results = search_chunks(query_embedding)

    # 3. Build context
    context = build_context(results)

    # 4. Generate answer
    answer = generate_answer(
        question,
        context
    )

    # 5. Return response
    return {
        "answer": answer,
        "sources": results["metadatas"][0]
    }