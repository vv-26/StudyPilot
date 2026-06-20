"""
PlanProgressTracker — concrete implementation of ProgressTracker.
"""
from datetime import datetime, timedelta, timezone

from app.interfaces.progress_tracker import ProgressTracker
from app.repositories.study_plan_repository import StudyPlanRepository


class PlanProgressTracker(ProgressTracker):
    def __init__(self, plan_repo: StudyPlanRepository, cache_ttl_seconds: int = 30):
        self._plan_repo = plan_repo
        self._cache: dict[str, list[str]] = {}
        self._cache_ttl_seconds = cache_ttl_seconds
        self._cache_ts: dict[str, datetime] = {}

    def mark_complete(self, plan_id: str, topic_id: str) -> None:
        self._plan_repo.update_completed_topics(plan_id, [topic_id])
        self._invalidate_cache(plan_id)

    def mark_incomplete(self, plan_id: str, topic_id: str) -> None:
        task = self._plan_repo.get_task_by_topic(plan_id, topic_id)
        if task is not None:
            task.state = "pending"
            self._plan_repo.session.commit()
        self._invalidate_cache(plan_id)

    def get_completion_pct(self, plan_id: str) -> float:
        plan = self._fetch_plan(plan_id)
        return plan.get_completion_pct() if plan else 0.0

    def get_completed_topics(self, plan_id: str) -> list[str]:
        if self._is_cache_valid(plan_id):
            return self._cache[plan_id]
        tasks = self._plan_repo.get_tasks_for_plan(plan_id)
        completed_topic_ids = []
        for task in tasks:
            if task.state == "done":
                for link in task.sub_topic_links:
                    completed_topic_ids.append(link.sub_topic.topic_id)
        self._cache[plan_id] = completed_topic_ids
        self._cache_ts[plan_id] = datetime.now(timezone.utc)
        return completed_topic_ids

    def get_remaining_topics(self, plan_id: str) -> list[str]:
        completed = set(self.get_completed_topics(plan_id))
        all_topics = self._get_all_topic_ids(plan_id)
        return [t for t in all_topics if t not in completed]

    def reset(self, plan_id: str) -> None:
        tasks = self._plan_repo.get_tasks_for_plan(plan_id)
        for task in tasks:
            task.state = "pending"
        self._plan_repo.session.commit()
        self._invalidate_cache(plan_id)

    def _fetch_plan(self, plan_id: str):
        return self._plan_repo.get_by_id(plan_id)

    def _get_all_topic_ids(self, plan_id: str) -> list[str]:
        tasks = self._plan_repo.get_tasks_for_plan(plan_id)
        topic_ids = []
        for task in tasks:
            for link in task.sub_topic_links:
                topic_ids.append(link.sub_topic.topic_id)
        return list(dict.fromkeys(topic_ids))

    def _is_cache_valid(self, plan_id: str) -> bool:
        if plan_id not in self._cache or plan_id not in self._cache_ts:
            return False
        age = (datetime.now(timezone.utc) - self._cache_ts[plan_id]).total_seconds()
        return age < self._cache_ttl_seconds

    def _invalidate_cache(self, plan_id: str) -> None:
        self._cache.pop(plan_id, None)
        self._cache_ts.pop(plan_id, None)

    def _persist(self, plan_id: str, completed: list[str]) -> None:
        self._plan_repo.update_completed_topics(plan_id, completed)
