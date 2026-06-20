"""
NLPClassifier — transformer-based zero-shot topic classification.
Higher accuracy than KeywordClassifier, at the cost of model load time.
"""
from app.interfaces.classifier import IClassifier


class NLPClassifier(IClassifier):
    def __init__(self, model_name: str, topics: list[str]):
        self._model_name = model_name
        self._topics = list(topics)
        self._pipeline = None
        self._confidence_threshold = 0.3
        self._fallback = "Uncategorized"
        self._ready = False
        self._last_confidence = 0.0

    def classify(self, text: str) -> str:
        if not self._topics:
            return self._fallback
        if not self.is_ready():
            self.load_model()
        result = self._run_inference(text)
        return self._apply_threshold(result)

    def batch_classify(self, texts: list[str]) -> list[str]:
        if not self.is_ready():
            self.load_model()
        return [self.classify(t) for t in texts]

    def get_confidence(self, text: str) -> float:
        if not self.is_ready():
            self.load_model()
        result = self._run_inference(text)
        scores = result.get("scores", [])
        return scores[0] if scores else 0.0

    def get_known_topics(self) -> list[str]:
        return list(self._topics)

    def is_ready(self) -> bool:
        return self._ready

    def load_model(self) -> None:
        from transformers import pipeline
        self._pipeline = pipeline("zero-shot-classification", model=self._model_name)
        self._ready = True

    def update_topics(self, topics: list[str]) -> None:
        self._topics = list(topics)

    def _run_inference(self, text: str) -> dict:
        truncated = self._truncate(text, max_tokens=512)
        return self._pipeline(truncated, candidate_labels=self._topics, multi_label=False)

    def _apply_threshold(self, scores: dict) -> str:
        labels = scores.get("labels", [])
        confidences = scores.get("scores", [])
        if not labels or not confidences:
            self._last_confidence = 0.0
            return self._fallback
        self._last_confidence = confidences[0]
        if confidences[0] < self._confidence_threshold:
            return self._fallback
        return labels[0]

    def _truncate(self, text: str, max_tokens: int) -> str:
        words = text.split()
        if len(words) <= max_tokens:
            return text
        return " ".join(words[:max_tokens])
