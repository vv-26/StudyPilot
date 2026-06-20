"""
Association (junction) ORM models, mapping M:N relationships from the ER diagram:

- StudentTopicProgressModel  -> "HasProgress" between STUDENT and TOPIC
- StudentSubjectModel        -> "Studies" between STUDENT and SUBJECT
- TaskSubTopicModel          -> "Targets" between TASK and SUB-TOPIC
"""
from datetime import datetime, timezone

from sqlalchemy import String, ForeignKey, Integer, Float, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class StudentTopicProgressModel(Base):
    """Maps the HasProgress associative entity (carries its own attributes)."""

    __tablename__ = "student_topic_progress"

    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("students.student_id", ondelete="CASCADE"), primary_key=True
    )
    topic_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("topics.topic_id", ondelete="CASCADE"), primary_key=True
    )
    revision_count: Mapped[int] = mapped_column(Integer, default=0)
    confidence: Mapped[float] = mapped_column(Float, default=0.0)  # 0.0 - 1.0
    last_studied: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    completion: Mapped[float] = mapped_column(Float, default=0.0)  # 0.0 - 1.0

    # Relationships
    student = relationship("StudentModel", back_populates="progress_entries")
    topic = relationship("TopicModel", back_populates="progress_entries")

    def __init__(self, student_id: str, topic_id: str, **kw):
        super().__init__(student_id=student_id, topic_id=topic_id, **kw)

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "topic_id": self.topic_id,
            "revision_count": self.revision_count,
            "confidence": self.confidence,
            "last_studied": self.last_studied.isoformat() if self.last_studied else None,
            "completion": self.completion,
        }

    def increment_revision(self) -> None:
        self.revision_count += 1

    def update_confidence(self, score: float) -> None:
        self.confidence = max(0.0, min(1.0, score))

    def update_completion(self, pct: float) -> None:
        self.completion = max(0.0, min(1.0, pct))

    def touch_last_studied(self) -> None:
        self.last_studied = datetime.now(timezone.utc)

    def is_mastered(self) -> bool:
        return self.confidence >= 0.8 and self.completion >= 1.0

    def __repr__(self) -> str:
        return f"<StudentTopicProgressModel student={self.student_id} topic={self.topic_id}>"


class StudentSubjectModel(Base):
    """Maps the M:N 'Studies' relationship between STUDENT and SUBJECT."""

    __tablename__ = "student_subjects"

    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("students.student_id", ondelete="CASCADE"), primary_key=True
    )
    subject_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("subjects.subject_id", ondelete="CASCADE"), primary_key=True
    )
    enrolled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    student = relationship("StudentModel", back_populates="subject_links")
    subject = relationship("SubjectModel", back_populates="student_links")

    def __init__(self, student_id: str, subject_id: str, **kw):
        super().__init__(student_id=student_id, subject_id=subject_id, **kw)

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "subject_id": self.subject_id,
            "enrolled_at": self.enrolled_at.isoformat() if self.enrolled_at else None,
        }

    def __repr__(self) -> str:
        return f"<StudentSubjectModel student={self.student_id} subject={self.subject_id}>"


class TaskSubTopicModel(Base):
    """Maps the N:M 'Targets' relationship between TASK and SUB-TOPIC."""

    __tablename__ = "task_sub_topics"

    task_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("tasks.task_id", ondelete="CASCADE"), primary_key=True
    )
    sub_topic_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("sub_topics.sub_topic_id", ondelete="CASCADE"), primary_key=True
    )

    task = relationship("TaskModel", back_populates="sub_topic_links")
    sub_topic = relationship("SubTopicModel", back_populates="task_links")

    def __init__(self, task_id: str, sub_topic_id: str, **kw):
        super().__init__(task_id=task_id, sub_topic_id=sub_topic_id, **kw)

    def to_dict(self) -> dict:
        return {"task_id": self.task_id, "sub_topic_id": self.sub_topic_id}

    def __repr__(self) -> str:
        return f"<TaskSubTopicModel task={self.task_id} subtopic={self.sub_topic_id}>"
