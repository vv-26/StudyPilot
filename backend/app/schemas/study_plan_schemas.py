"""
Pydantic schemas for the Study Planning Engine endpoints.
"""
from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field


class PlanRequestSchema(BaseModel):
    exam_date: date
    daily_hours: float = Field(..., gt=0, le=24)
    subjects: list[str] = Field(default_factory=list)  # subject names, e.g. "Operating Systems"
    plan_name: Optional[str] = "My Study Plan"


class TaskResponse(BaseModel):
    task_id: str
    plan_id: str
    task: str
    estimated_time: float
    due_date: date
    state: str

    model_config = {"from_attributes": True}


class PlanResponse(BaseModel):
    plan_id: str
    student_id: str
    plan_name: str
    status: str
    created_at: datetime
    tasks: list[TaskResponse] = []
    completion_pct: float = 0.0

    model_config = {"from_attributes": True}


class MarkCompleteSchema(BaseModel):
    topic_id: str
