from typing import List, Optional
from pydantic import BaseModel, Field


class DocumentRecord(BaseModel):
    document_id: str
    file_name: str
    total_pages: int
    uploaded_at: str
    chunk_count: int


class ChunkRecord(BaseModel):
    chunk_id: str
    document_id: str
    page_number: int
    text: str
    embedding: Optional[List[float]] = None


class SourceCitation(BaseModel):
    document_name: str
    page_number: int
    snippet: str
    score: float


class ChatRequest(BaseModel):
    question: str = Field(..., description="The student's question")
    session_id: Optional[str] = Field(None, description="Chat session ID for context retention")
    api_key: Optional[str] = Field(None, description="Optional LLM API key passed from UI")
    provider: Optional[str] = Field("auto", description="LLM provider: gemini, groq, openai, auto")


class ChatResponse(BaseModel):
    session_id: str
    question: str
    answer: str
    sources: List[SourceCitation]
    is_out_of_scope: bool = False


class MessageRecord(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    sources: Optional[List[SourceCitation]] = None
    timestamp: str


class ConversationSession(BaseModel):
    session_id: str
    created_at: str
    messages: List[MessageRecord] = []


class HealthResponse(BaseModel):
    status: str
    total_documents: int
    total_chunks: int
    embedding_model: str
    llm_provider: str
