"""
KeywordClassifier — rule-based topic classification using keyword matching.
Zero model-load time; suitable as a default/fallback classifier.
"""
import json
import os
import re

from app.interfaces.classifier import IClassifier


class KeywordClassifier(IClassifier):
    def __init__(self, rules_path: str):
        self._rules_path = rules_path
        self._rules: dict[str, list[str]] = {}
        self._default_topic = "Uncategorized"
        self._loaded = False
        self._last_confidence = 0.0
        self._load_rules(rules_path)

    def classify(self, text: str) -> str:
        tokens = self._normalize(text).split()
        scores = self._score_topics(tokens)
        if not scores or max(scores.values()) == 0:
            self._last_confidence = 0.0
            return self._default_topic
        best_topic = max(scores, key=scores.get)
        total = sum(scores.values()) or 1
        self._last_confidence = scores[best_topic] / total
        return best_topic

    def batch_classify(self, texts: list[str]) -> list[str]:
        return [self.classify(t) for t in texts]

    def get_confidence(self, text: str) -> float:
        # classify() also sets _last_confidence as a side effect, but we
        # keep this pure by recomputing without mutating state semantics.
        tokens = self._normalize(text).split()
        scores = self._score_topics(tokens)
        if not scores or max(scores.values()) == 0:
            return 0.0
        total = sum(scores.values()) or 1
        return max(scores.values()) / total

    def get_known_topics(self) -> list[str]:
        return list(self._rules.keys())

    def is_ready(self) -> bool:
        return self._loaded

    def reload_rules(self) -> None:
        self._load_rules(self._rules_path)

    def update_topics(self, topics: list[str]) -> None:
        """
        Adds syllabus-derived topics as classification targets. For any
        topic not already present in the keyword rules file, the topic's
        own name is used as its (single) keyword, so questions mentioning
        the topic name get matched even without a curated rules entry.
        """
        for topic_name in topics:
            if topic_name not in self._rules:
                self._rules[topic_name] = [
                    word.lower() for word in topic_name.split() if len(word) > 2
                ]

    def _load_rules(self, path: str) -> dict:
        if not os.path.exists(path):
            self._rules = {}
            self._loaded = True
            return self._rules
        with open(path, "r", encoding="utf-8") as f:
            self._rules = json.load(f)
        self._loaded = True
        return self._rules

    def _normalize(self, text: str) -> str:
        return re.sub(r"[^a-z0-9\s]", " ", text.lower())

    def _score_topics(self, tokens: list[str]) -> dict[str, int]:
        token_set = tokens
        scores: dict[str, int] = {}
        for topic, keywords in self._rules.items():
            score = sum(token_set.count(kw.lower()) for kw in keywords)
            scores[topic] = score
        return scores
