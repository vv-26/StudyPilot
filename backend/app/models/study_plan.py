"""
StudyPlanModel — corresponds to the STUDYPLAN entity in the ER diagram.
"""
from datetime import datetime, timezone

from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models._helpers import generate_uuid


class StudyPlanModel(Base):
    __tablename__ = "study_plans"

    plan_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("students.student_id", ondelete="CASCADE"), nullable=False
    )
    plan_name: Mapped[str] = mapped_column(String(150), nullable=False)
    status: Mapped[str] = mapped_column(String(30), default="active")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    student = relationship("StudentModel", back_populates="study_plans")
    tasks = relationship(
        "TaskModel", back_populates="plan", cascade="all, delete-orphan"
    )

    def __init__(self, student_id: str, plan_name: str, **kw):
        super().__init__(student_id=student_id, plan_name=plan_name, **kw)

    def to_dict(self) -> dict:
        return {
            "plan_id": self.plan_id,
            "student_id": self.student_id,
            "plan_name": self.plan_name,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

    def get_task_count(self) -> int:
        return len(self.tasks or [])

    def get_completion_pct(self) -> float:
        tasks = self.tasks or []
        if not tasks:
            return 0.0
        done = sum(1 for t in tasks if t.state == "done")
        return round((done / len(tasks)) * 100, 2)

    def is_complete(self) -> bool:
        tasks = self.tasks or []
        return bool(tasks) and all(t.state == "done" for t in tasks)

    def __repr__(self) -> str:
        return f"<StudyPlanModel id={self.plan_id} name={self.plan_name}>"
