"""
QuestionModel — corresponds to the QUESTION entity in the ER diagram.
"""
from sqlalchemy import String, ForeignKey, Integer, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models._helpers import generate_uuid


class QuestionModel(Base):
    __tablename__ = "questions"

    question_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    topic_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("topics.topic_id", ondelete="CASCADE"), nullable=False
    )
    text: Mapped[str] = mapped_column(Text, nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    marks: Mapped[int] = mapped_column(Integer, default=0)
    is_repeated: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    topic = relationship("TopicModel", back_populates="questions")

    def __init__(self, topic_id: str, text: str, year: int, marks: int = 0, **kw):
        super().__init__(topic_id=topic_id, text=text, year=year, marks=marks, **kw)

    def to_dict(self) -> dict:
        return {
            "question_id": self.question_id,
            "topic_id": self.topic_id,
            "text": self.text,
            "year": self.year,
            "marks": self.marks,
            "is_repeated": self.is_repeated,
        }

    def get_topic_name(self) -> str:
        return self.topic.topic_name if self.topic else ""

    def flag_as_repeated(self) -> None:
        self.is_repeated = True

    def __repr__(self) -> str:
        return f"<QuestionModel id={self.question_id} year={self.year}>"
