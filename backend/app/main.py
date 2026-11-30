from fastapi import FastAPI
from app.api.chat import router as chat_router
from app.api.documents import router as documents_router

app = FastAPI(
    title = "ResearchMate AI",
    description = "AI-powered research assistant using RAG",
    version = "1.0.0"
)

app.include_router(
    chat_router,
    prefix = "/api",
    tags = ["Chat"]
)

app.include_router(
    documents_router,
    prefix = "/api",
    tags = ["Documents"]
)

@app.get('/')
def home():
    return {
        "message": "Welcome to ResearchMate AI"
    }

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }