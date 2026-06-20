"""
TopicModel — corresponds to the TOPIC entity in the ER diagram.

`frequency` is a derived attribute (dashed in the ER diagram): it is
recomputed from the related QuestionModel rows rather than being the
single source of truth. It is persisted as a denormalized cache column
that PYQAnalysisService refreshes after each PYQ ingestion, so reads
remain cheap.
"""
from sqlalchemy import String, ForeignKey, Integer, Float
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models._helpers import generate_uuid


class TopicModel(Base):
    __tablename__ = "topics"

    topic_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    subject_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("subjects.subject_id", ondelete="CASCADE"), nullable=False
    )
    topic_name: Mapped[str] = mapped_column(String(200), nullable=False)
    frequency: Mapped[int] = mapped_column(Integer, default=0)  # derived/cached
    weightage_score: Mapped[float] = mapped_column(Float, default=0.0)

    # Relationships
    subject = relationship("SubjectModel", back_populates="topics")
    sub_topics = relationship(
        "SubTopicModel", back_populates="topic", cascade="all, delete-orphan"
    )
    questions = relationship(
        "QuestionModel", back_populates="topic", cascade="all, delete-orphan"
    )
    progress_entries = relationship(
        "StudentTopicProgressModel", back_populates="topic", cascade="all, delete-orphan"
    )

    def __init__(self, subject_id: str, topic_name: str, **kw):
        super().__init__(subject_id=subject_id, topic_name=topic_name, **kw)

    def to_dict(self) -> dict:
        return {
            "topic_id": self.topic_id,
            "subject_id": self.subject_id,
            "topic_name": self.topic_name,
            "frequency": self.frequency,
            "weightage_score": self.weightage_score,
        }

    def compute_frequency(self) -> int:
        """Recompute frequency from the count of related questions."""
        return len(self.questions or [])

    def get_weightage_score(self) -> float:
        return self.weightage_score

    def get_question_count(self) -> int:
        return len(self.questions or [])

    def __repr__(self) -> str:
        return f"<TopicModel id={self.topic_id} name={self.topic_name}>"
