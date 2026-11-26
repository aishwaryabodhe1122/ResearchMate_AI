from fastapi import FastAPI

app = FastAPI(
    title = "ResearchMate AI",
    description = "AI-powered research assistant",
    version = "1.0.0"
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