"""
QuestionRepository — data access for QuestionModel.
"""
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.question import QuestionModel
from app.models.topic import TopicModel
from app.repositories.base_repository import BaseRepository


class QuestionRepository(BaseRepository[QuestionModel]):
    model = QuestionModel

    def __init__(self, session: Session):
        super().__init__(session)

    def bulk_insert(self, questions: list[QuestionModel]) -> None:
        self.session.add_all(questions)
        self.session.commit()

    def get_by_topic(self, topic_id: str) -> list[QuestionModel]:
        return (
            self.session.query(QuestionModel)
            .filter(QuestionModel.topic_id == topic_id)
            .all()
        )

    def get_by_subject(self, subject_id: str) -> list[QuestionModel]:
        return (
            self.session.query(QuestionModel)
            .join(TopicModel, QuestionModel.topic_id == TopicModel.topic_id)
            .filter(TopicModel.subject_id == subject_id)
            .all()
        )

    def get_repeated(self, subject_id: Optional[str] = None) -> list[QuestionModel]:
        query = self.session.query(QuestionModel).filter(QuestionModel.is_repeated == True)  # noqa: E712
        if subject_id:
            query = query.join(TopicModel, QuestionModel.topic_id == TopicModel.topic_id).filter(
                TopicModel.subject_id == subject_id
            )
        return query.all()

    def count_by_topic(self) -> dict[str, int]:
        """Returns {topic_id: question_count} for frequency/weightage analysis."""
        rows = (
            self.session.query(QuestionModel.topic_id, func.count(QuestionModel.question_id))
            .group_by(QuestionModel.topic_id)
            .all()
        )
        return {topic_id: count for topic_id, count in rows}

    def search(
        self,
        topic_id: Optional[str] = None,
        year: Optional[int] = None,
        keyword: Optional[str] = None,
        question_type: Optional[str] = None,
    ) -> list[QuestionModel]:
        query = self.session.query(QuestionModel)
        if topic_id:
            query = query.filter(QuestionModel.topic_id == topic_id)
        if year:
            query = query.filter(QuestionModel.year == year)
        if keyword:
            query = query.filter(QuestionModel.text.ilike(f"%{keyword}%"))
        # question_type not modeled as a column in the ER diagram; reserved
        # for future use (e.g. derived from `marks` or text heuristics).
        return query.all()
