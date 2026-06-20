"""
StudyPlannerService — generates personalized study schedules based on
exam date, topic weightage, and available study hours.
"""
from datetime import date, timedelta

from app.interfaces.progress_tracker import ProgressTracker
from app.models.study_plan import StudyPlanModel
from app.models.task import TaskModel
from app.models.associations import TaskSubTopicModel
from app.repositories.study_plan_repository import StudyPlanRepository
from app.repositories.topic_repository import TopicRepository
from app.services.base_service import BaseService


class StudyPlannerService(BaseService):
    def __init__(
        self,
        plan_repo: StudyPlanRepository,
        topic_repo: TopicRepository,
        progress_tracker: ProgressTracker,
    ):
        super().__init__()
        self.plan_repo = plan_repo
        self.topic_repo = topic_repo
        # DIP/ISP: depends on the ProgressTracker abstraction.
        self.progress_tracker = progress_tracker

    def generate_plan(
        self,
        student_id: str,
        exam_date: date,
        daily_hrs: float,
        subjects: list[str],
        plan_name: str = "My Study Plan",
    ) -> StudyPlanModel:
        today = date.today()
        days_remaining = max((exam_date - today).days, 1)

        # Gather all topics for the selected subjects
        all_topics: list[dict] = []
        for subject_id in subjects:
            for topic in self.topic_repo.get_by_subject(subject_id):
                all_topics.append({
                    "topic_id": topic.topic_id,
                    "topic_name": topic.topic_name,
                    "weightage_score": topic.weightage_score,
                    "frequency": topic.frequency,
                    "sub_topics": self.topic_repo.get_sub_topics(topic.topic_id),
                })

        prioritized = self._prioritize_topics(all_topics)
        schedule = self._build_schedule(prioritized, days_remaining, daily_hrs)

        plan = StudyPlanModel(student_id=student_id, plan_name=plan_name, status="active")
        self.plan_repo.create(plan)

        for day_offset, topics_for_day in schedule.items():
            due = today + timedelta(days=day_offset)
            for topic_entry in topics_for_day:
                task = TaskModel(
                    plan_id=plan.plan_id,
                    task=f"Study: {topic_entry['topic_name']}",
                    estimated_time=topic_entry["estimated_hours"],
                    due_date=due,
                    state="pending",
                )
                self.plan_repo.session.add(task)
                self.plan_repo.session.flush()  # get task.task_id before linking

                for sub_topic in topic_entry["sub_topics"]:
                    link = TaskSubTopicModel(task_id=task.task_id, sub_topic_id=sub_topic.sub_topic_id)
                    self.plan_repo.session.add(link)

        self.plan_repo.session.commit()
        self.plan_repo.session.refresh(plan)
        return plan

    def _prioritize_topics(self, topics: list[dict]) -> list[dict]:
        """
        Priority is driven primarily by PYQ weightage_score (frequency-based),
        with a secondary boost for topics that have many sub-topics
        (treated as a proxy for remaining-syllabus breadth/importance).
        """
        for topic in topics:
            sub_topic_count = len(topic["sub_topics"])
            topic["priority_score"] = topic["weightage_score"] * 0.8 + min(sub_topic_count, 5) * 0.04
            topic["estimated_hours"] = self._estimate_effort(topic)
        return sorted(topics, key=lambda t: t["priority_score"], reverse=True)

    def _estimate_effort(self, topic: dict) -> float:
        """
        Effort estimate (hours) scales with weightage and number of
        sub-topics, with a sensible floor and ceiling.
        """
        base = 1.0
        weightage_bonus = topic["weightage_score"] * 4.0
        sub_topic_bonus = 0.5 * len(topic["sub_topics"])
        estimate = base + weightage_bonus + sub_topic_bonus
        return round(max(0.5, min(estimate, 6.0)), 2)

    def _build_schedule(self, topics: list[dict], days: int, daily_hrs: float) -> dict[int, list[dict]]:
        """
        Greedily distributes topics across `days`, filling each day up to
        `daily_hrs`. Returns {day_offset: [topic_entry, ...]}.
        """
        schedule: dict[int, list[dict]] = {d: [] for d in range(days)}
        remaining_hours = {d: daily_hrs for d in range(days)}

        for topic in topics:
            placed = False
            for d in range(days):
                if remaining_hours[d] >= topic["estimated_hours"]:
                    schedule[d].append(topic)
                    remaining_hours[d] -= topic["estimated_hours"]
                    placed = True
                    break
            if not placed:
                # Place on the day with the most remaining capacity
                best_day = max(remaining_hours, key=remaining_hours.get)
                schedule[best_day].append(topic)
                remaining_hours[best_day] = max(0.0, remaining_hours[best_day] - topic["estimated_hours"])

        return schedule

    def mark_topic_complete(self, plan_id: str, topic_id: str) -> None:
        self.progress_tracker.mark_complete(plan_id, topic_id)
