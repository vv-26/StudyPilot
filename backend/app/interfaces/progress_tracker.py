"""
ProgressTracker — interface owned by StudyPlannerService, segregated out
of the planner's own responsibilities (Interface Segregation Principle).
Implemented by PlanProgressTracker.
"""
from abc import ABC, abstractmethod


class ProgressTracker(ABC):
    """Contract for tracking topic-completion progress within a study plan."""

    @abstractmethod
    def mark_complete(self, plan_id: str, topic_id: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def mark_incomplete(self, plan_id: str, topic_id: str) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_completion_pct(self, plan_id: str) -> float:
        raise NotImplementedError

    @abstractmethod
    def get_completed_topics(self, plan_id: str) -> list[str]:
        raise NotImplementedError

    @abstractmethod
    def get_remaining_topics(self, plan_id: str) -> list[str]:
        raise NotImplementedError

    @abstractmethod
    def reset(self, plan_id: str) -> None:
        raise NotImplementedError
