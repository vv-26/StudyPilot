"""
TaskModel — corresponds to the TASK entity in the ER diagram.
"""
from datetime import date

from sqlalchemy import String, ForeignKey, Float, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models._helpers import generate_uuid


class TaskModel(Base):
    __tablename__ = "tasks"

    task_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    plan_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("study_plans.plan_id", ondelete="CASCADE"), nullable=False
    )
    task: Mapped[str] = mapped_column(String(255), nullable=False)
    estimated_time: Mapped[float] = mapped_column(Float, default=0.0)  # hours
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    state: Mapped[str] = mapped_column(String(20), default="pending")  # pending|in_progress|done

    # Relationships
    plan = relationship("StudyPlanModel", back_populates="tasks")
    sub_topic_links = relationship(
        "TaskSubTopicModel", back_populates="task", cascade="all, delete-orphan"
    )

    def __init__(self, plan_id: str, task: str, estimated_time: float, due_date: date, **kw):
        super().__init__(
            plan_id=plan_id, task=task, estimated_time=estimated_time, due_date=due_date, **kw
        )

    def to_dict(self) -> dict:
        return {
            "task_id": self.task_id,
            "plan_id": self.plan_id,
            "task": self.task,
            "estimated_time": self.estimated_time,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "state": self.state,
        }

    def is_overdue(self) -> bool:
        return self.due_date < date.today() and self.state != "done"

    def is_done(self) -> bool:
        return self.state == "done"

    def mark_done(self) -> None:
        self.state = "done"

    def __repr__(self) -> str:
        return f"<TaskModel id={self.task_id} task={self.task!r}>"
