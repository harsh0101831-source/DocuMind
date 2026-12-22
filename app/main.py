from fastapi import FastAPI
from pydantic import BaseModel

from app.rag.pipeline import ask_question
from app.api.documents import router as documents_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="DocuMind API",
    description="Multi-Document RAG Assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router)

class ChatRequest(BaseModel):
    question: str

@app.get("/health")
def health_check():
    return {"status": "DocuMind API is running"}

@app.post("/chat")
def chat(request: ChatRequest):
    result = ask_question(request.question)
    return result