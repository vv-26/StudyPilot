"""
Pydantic schemas for document upload/management endpoints.
"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    document_id: str
    subject_id: Optional[str] = None
    name: str
    file_type: str
    status: str
    size_bytes: int
    chunk_count: int
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class StatusResponse(BaseModel):
    document_id: str
    status: str
    chunk_count: int
