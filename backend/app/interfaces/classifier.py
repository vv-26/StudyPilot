"""
IClassifier — strategy interface for PYQ topic classification.
Implemented by KeywordClassifier and NLPClassifier.
"""
from abc import ABC, abstractmethod


class IClassifier(ABC):
    """Contract for any class capable of classifying question text into topics."""

    @abstractmethod
    def classify(self, text: str) -> str:
        """Return the topic name (or topic identifier) for the given text."""
        raise NotImplementedError

    @abstractmethod
    def batch_classify(self, texts: list[str]) -> list[str]:
        """Classify many texts at once; returns a list of topic names in order."""
        raise NotImplementedError

    @abstractmethod
    def get_confidence(self, text: str) -> float:
        """Return a 0.0-1.0 confidence score for the most recent classification."""
        raise NotImplementedError

    @abstractmethod
    def get_known_topics(self) -> list[str]:
        """Return the list of topic labels this classifier can assign."""
        raise NotImplementedError

    @abstractmethod
    def is_ready(self) -> bool:
        """Return True if the classifier has finished any required setup/loading."""
        raise NotImplementedError

    @abstractmethod
    def update_topics(self, topics: list[str]) -> None:
        """Update the set of topics this classifier can assign, typically
        sourced from a subject's syllabus-derived topic list."""
        raise NotImplementedError
