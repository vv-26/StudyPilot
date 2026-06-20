"""
StudentModel — corresponds to the STUDENT entity in the ER diagram.
"""
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models._helpers import generate_uuid


class StudentModel(Base):
    __tablename__ = "students"

    student_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    stu_name: Mapped[str] = mapped_column(String(120), nullable=False)
    stu_email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    study_plans = relationship(
        "StudyPlanModel", back_populates="student", cascade="all, delete-orphan"
    )
    insights = relationship(
        "InsightModel", back_populates="student", cascade="all, delete-orphan"
    )
    progress_entries = relationship(
        "StudentTopicProgressModel", back_populates="student", cascade="all, delete-orphan"
    )
    subject_links = relationship(
        "StudentSubjectModel", back_populates="student", cascade="all, delete-orphan"
    )

    def __init__(self, stu_name: str, stu_email: str, password_hash: str, **kw):
        super().__init__(stu_name=stu_name, stu_email=stu_email, password_hash=password_hash, **kw)

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "stu_name": self.stu_name,
            "stu_email": self.stu_email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "is_active": self.is_active,
        }

    def get_full_name(self) -> str:
        return self.stu_name

    def __repr__(self) -> str:
        return f"<StudentModel id={self.student_id} email={self.stu_email}>"
