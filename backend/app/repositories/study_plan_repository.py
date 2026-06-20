"""
StudyPlanRepository — data access for StudyPlanModel and related TaskModel rows.
"""
from typing import Optional

from sqlalchemy.orm import Session

from app.models.study_plan import StudyPlanModel
from app.models.task import TaskModel
from app.repositories.base_repository import BaseRepository


class StudyPlanRepository(BaseRepository[StudyPlanModel]):
    model = StudyPlanModel

    def __init__(self, session: Session):
        super().__init__(session)

    def get_latest_for_user(self, student_id: str) -> Optional[StudyPlanModel]:
        return (
            self.session.query(StudyPlanModel)
            .filter(StudyPlanModel.student_id == student_id)
            .order_by(StudyPlanModel.created_at.desc())
            .first()
        )

    def get_all_for_user(self, student_id: str) -> list[StudyPlanModel]:
        return (
            self.session.query(StudyPlanModel)
            .filter(StudyPlanModel.student_id == student_id)
            .order_by(StudyPlanModel.created_at.desc())
            .all()
        )

    def get_tasks_for_plan(self, plan_id: str) -> list[TaskModel]:
        return self.session.query(TaskModel).filter(TaskModel.plan_id == plan_id).all()

    def get_task_by_topic(self, plan_id: str, topic_id: str) -> Optional[TaskModel]:
        """
        Best-effort lookup of a task within a plan that targets the given topic,
        via the task -> sub_topic -> topic chain.
        """
        from app.models.sub_topic import SubTopicModel
        from app.models.associations import TaskSubTopicModel

        return (
            self.session.query(TaskModel)
            .join(TaskSubTopicModel, TaskModel.task_id == TaskSubTopicModel.task_id)
            .join(SubTopicModel, TaskSubTopicModel.sub_topic_id == SubTopicModel.sub_topic_id)
            .filter(TaskModel.plan_id == plan_id, SubTopicModel.topic_id == topic_id)
            .first()
        )

    def update_completed_topics(self, plan_id: str, topic_ids: list[str]) -> None:
        """
        Marks tasks linked (via sub-topics) to the given topic_ids as done
        for the specified plan.
        """
        for topic_id in topic_ids:
            task = self.get_task_by_topic(plan_id, topic_id)
            if task is not None:
                task.state = "done"
        self.session.commit()

    def search(self, status: Optional[str] = None, student_id: Optional[str] = None) -> list[StudyPlanModel]:
        query = self.session.query(StudyPlanModel)
        if status:
            query = query.filter(StudyPlanModel.status == status)
        if student_id:
            query = query.filter(StudyPlanModel.student_id == student_id)
        return query.all()
