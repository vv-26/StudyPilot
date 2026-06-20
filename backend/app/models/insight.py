"""
InsightModel — corresponds to the INSIGHT entity in the ER diagram.
"""
from datetime import datetime, timezone

from sqlalchemy import String, ForeignKey, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models._helpers import generate_uuid


class InsightModel(Base):
    __tablename__ = "insights"

    insight_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    student_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("students.student_id", ondelete="CASCADE"), nullable=False
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    student = relationship("StudentModel", back_populates="insights")

    def __init__(self, student_id: str, message: str, **kw):
        super().__init__(student_id=student_id, message=message, **kw)

    def to_dict(self) -> dict:
        return {
            "insight_id": self.insight_id,
            "student_id": self.student_id,
            "message": self.message,
            "generated_at": self.generated_at.isoformat() if self.generated_at else None,
        }

    def get_age_hours(self) -> float:
        if not self.generated_at:
            return 0.0
        delta = datetime.now(timezone.utc) - self.generated_at
        return round(delta.total_seconds() / 3600, 2)

    def __repr__(self) -> str:
        return f"<InsightModel id={self.insight_id}>"
