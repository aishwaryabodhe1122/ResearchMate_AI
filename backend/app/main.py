from fastapi import FastAPI
from app.api.chat import router as chat_router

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