"""
SubjectModel — corresponds to the SUBJECT entity in the ER diagram.
"""
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models._helpers import generate_uuid


class SubjectModel(Base):
    __tablename__ = "subjects"

    subject_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    sub_name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)

    # Relationships
    topics = relationship(
        "TopicModel", back_populates="subject", cascade="all, delete-orphan"
    )
    student_links = relationship(
        "StudentSubjectModel", back_populates="subject", cascade="all, delete-orphan"
    )

    def __init__(self, sub_name: str, **kw):
        super().__init__(sub_name=sub_name, **kw)

    def to_dict(self) -> dict:
        return {"subject_id": self.subject_id, "sub_name": self.sub_name}

    def get_topic_count(self) -> int:
        return len(self.topics or [])

    def __repr__(self) -> str:
        return f"<SubjectModel id={self.subject_id} name={self.sub_name}>"
