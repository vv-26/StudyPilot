"""
SubTopicModel — corresponds to the SUB-TOPIC entity in the ER diagram.
"""
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models._helpers import generate_uuid


class SubTopicModel(Base):
    __tablename__ = "sub_topics"

    sub_topic_id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )
    topic_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("topics.topic_id", ondelete="CASCADE"), nullable=False
    )
    sub_topic_name: Mapped[str] = mapped_column(String(200), nullable=False)

    # Relationships
    topic = relationship("TopicModel", back_populates="sub_topics")
    task_links = relationship(
        "TaskSubTopicModel", back_populates="sub_topic", cascade="all, delete-orphan"
    )

    def __init__(self, topic_id: str, sub_topic_name: str, **kw):
        super().__init__(topic_id=topic_id, sub_topic_name=sub_topic_name, **kw)

    def to_dict(self) -> dict:
        return {
            "sub_topic_id": self.sub_topic_id,
            "topic_id": self.topic_id,
            "sub_topic_name": self.sub_topic_name,
        }

    def get_parent_topic(self) -> "TopicModel":
        return self.topic

    def __repr__(self) -> str:
        return f"<SubTopicModel id={self.sub_topic_id} name={self.sub_topic_name}>"
