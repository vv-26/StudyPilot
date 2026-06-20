"""
Pydantic schemas for PYQ analysis endpoints.
"""
from typing import Optional

from pydantic import BaseModel


class QuestionFilter(BaseModel):
    topic_id: Optional[str] = None
    subject_id: Optional[str] = None
    year: Optional[int] = None
    keyword: Optional[str] = None
    question_type: Optional[str] = None


class QuestionResponse(BaseModel):
    question_id: str
    topic_id: str
    text: str
    year: int
    marks: int
    is_repeated: bool

    model_config = {"from_attributes": True}


class TopicResponse(BaseModel):
    topic_id: str
    subject_id: str
    topic_name: str
    frequency: int
    weightage_score: float

    model_config = {"from_attributes": True}
