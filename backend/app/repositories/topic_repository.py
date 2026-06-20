"""
TopicRepository — data access for TopicModel, SubjectModel, SubTopicModel,
and StudentTopicProgressModel (the "HasProgress" associative entity).
"""
from typing import Optional

from sqlalchemy.orm import Session

from app.models.topic import TopicModel
from app.models.subject import SubjectModel
from app.models.sub_topic import SubTopicModel
from app.models.associations import StudentTopicProgressModel
from app.repositories.base_repository import BaseRepository


class TopicRepository(BaseRepository[TopicModel]):
    model = TopicModel

    def __init__(self, session: Session):
        super().__init__(session)

    # --- Subject helpers -------------------------------------------------
    def get_or_create_subject(self, sub_name: str) -> SubjectModel:
        subject = self.get_subject_by_name(sub_name)
        if subject is None:
            subject = SubjectModel(sub_name=sub_name)
            self.session.add(subject)
            self.session.commit()
            self.session.refresh(subject)
        return subject

    def get_subject_by_name(self, sub_name: str) -> Optional[SubjectModel]:
        return (
            self.session.query(SubjectModel)
            .filter(SubjectModel.sub_name.ilike(sub_name.strip()))
            .first()
        )

    def get_all_subjects(self) -> list[SubjectModel]:
        return self.session.query(SubjectModel).all()

    # --- Topic helpers -----------------------------------------------------
    def get_by_subject(self, subject_id: str) -> list[TopicModel]:
        return (
            self.session.query(TopicModel)
            .filter(TopicModel.subject_id == subject_id)
            .all()
        )

    def get_or_create_topic(self, subject_id: str, topic_name: str) -> TopicModel:
        topic = (
            self.session.query(TopicModel)
            .filter(TopicModel.subject_id == subject_id, TopicModel.topic_name == topic_name)
            .first()
        )
        if topic is None:
            topic = TopicModel(subject_id=subject_id, topic_name=topic_name)
            self.session.add(topic)
            self.session.commit()
            self.session.refresh(topic)
        return topic

    def save_syllabus_structure(self, subject_id: str, structure: list[dict]) -> list[TopicModel]:
        """
        Bulk-creates topics and their sub-topics from a parsed syllabus
        structure, e.g.:
            [{"topic": "Operating Systems", "sub_topics": ["Scheduling", "Deadlocks"]}, ...]
        Existing topics/sub-topics with the same name are reused (no duplicates).
        """
        created_topics = []
        for entry in structure:
            topic_name = entry.get("topic", "").strip()
            if not topic_name:
                continue
            topic = self.get_or_create_topic(subject_id, topic_name)
            for sub_name in entry.get("sub_topics", []):
                sub_name = sub_name.strip()
                if sub_name:
                    self.get_or_create_sub_topic(topic.topic_id, sub_name)
            created_topics.append(topic)
        return created_topics

    def update_weightage(self, topic_id: str, frequency: int, score: float) -> None:
        topic = self.get_by_id(topic_id)
        if topic is not None:
            topic.frequency = frequency
            topic.weightage_score = score
            self.session.commit()

    # --- Sub-topic helpers --------------------------------------------------
    def get_sub_topics(self, topic_id: str) -> list[SubTopicModel]:
        return (
            self.session.query(SubTopicModel)
            .filter(SubTopicModel.topic_id == topic_id)
            .all()
        )

    def get_or_create_sub_topic(self, topic_id: str, sub_topic_name: str) -> SubTopicModel:
        sub_topic = (
            self.session.query(SubTopicModel)
            .filter(SubTopicModel.topic_id == topic_id, SubTopicModel.sub_topic_name == sub_topic_name)
            .first()
        )
        if sub_topic is None:
            sub_topic = SubTopicModel(topic_id=topic_id, sub_topic_name=sub_topic_name)
            self.session.add(sub_topic)
            self.session.commit()
            self.session.refresh(sub_topic)
        return sub_topic

    # --- Progress (HasProgress associative entity) -------------------------
    def get_progress(self, student_id: str, topic_id: str) -> Optional[StudentTopicProgressModel]:
        return self.session.get(StudentTopicProgressModel, (student_id, topic_id))

    def get_or_create_progress(self, student_id: str, topic_id: str) -> StudentTopicProgressModel:
        progress = self.get_progress(student_id, topic_id)
        if progress is None:
            progress = StudentTopicProgressModel(student_id=student_id, topic_id=topic_id)
            self.session.add(progress)
            self.session.commit()
            self.session.refresh(progress)
        return progress

    def get_progress_for_student(self, student_id: str) -> list[StudentTopicProgressModel]:
        return (
            self.session.query(StudentTopicProgressModel)
            .filter(StudentTopicProgressModel.student_id == student_id)
            .all()
        )

    def search(self, subject_id: Optional[str] = None, name_contains: Optional[str] = None) -> list[TopicModel]:
        query = self.session.query(TopicModel)
        if subject_id:
            query = query.filter(TopicModel.subject_id == subject_id)
        if name_contains:
            query = query.filter(TopicModel.topic_name.ilike(f"%{name_contains}%"))
        return query.all()
