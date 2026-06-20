"""
Pydantic schemas for AI doubt-solving (RAG chat) endpoints.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class QuerySchema(BaseModel):
    query: str = Field(..., min_length=1)
    session_id: Optional[str] = None


class SourceRef(BaseModel):
    document_name: str
    excerpt: str
    score: Optional[float] = None


class ChatResponse(BaseModel):
    id: str
    role: str  # "user" | "assistant"
    content: str
    sources: list[SourceRef] = []
    timestamp: datetime
    session_id: str
