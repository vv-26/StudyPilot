"""
PYQAnalysisService — OCR, question extraction, topic classification, and
weightage analysis for previous-year question papers.
"""
import re

from app.interfaces.text_extractor import ITextExtractor
from app.interfaces.classifier import IClassifier
from app.models.question import QuestionModel
from app.repositories.question_repository import QuestionRepository
from app.repositories.topic_repository import TopicRepository
from app.services.base_service import BaseService


# A question is identified by a line that starts with an optional number
# followed by '.' or ')' — e.g. "1." (on its own line) or "1. What is..." (with text)
QUESTION_START_RE = re.compile(r"^\s*(\d{1,2})[\.\)]\s*(.*)")
# K-Level and CO lines typically follow this pattern
K_LEVEL_RE = re.compile(r"^[Kk]-level\s*[:=]?\s*(.+)", re.IGNORECASE)
CO_RE = re.compile(r"^[Cc][Oo]\s*[:=]?\s*(.+)", re.IGNORECASE)


class PYQAnalysisService(BaseService):
    def __init__(
        self,
        ocr_extractor: ITextExtractor,
        pdf_extractor: ITextExtractor,
        question_repo: QuestionRepository,
        topic_repo: TopicRepository,
        classifier: IClassifier,
    ):
        super().__init__()
        # DIP: depends on ITextExtractor / IClassifier abstractions.
        self.ocr_extractor = ocr_extractor
        self.pdf_extractor = pdf_extractor
        self.question_repo = question_repo
        self.topic_repo = topic_repo
        self.classifier = classifier

    def process_pyq(self, file_path: str, year: int, subject_id: str) -> list[QuestionModel]:
        text = self.pdf_extractor.extract(file_path)
        #text = self.ocr_extractor.extract(file_path)
        raw_questions = self._extract_questions(text)

        # Use the syllabus-derived topics for this subject (populated via
        # SyllabusParserService) instead of a hardcoded/startup topic list.
        known_topics = self._get_known_topic_names(subject_id)
        if known_topics:
            self.classifier.update_topics(known_topics)

        created: list[QuestionModel] = []
        for raw_text, marks in raw_questions:
            topic_name = self.classify_topic(raw_text)
            topic = self.topic_repo.get_or_create_topic(subject_id, topic_name)
            question = QuestionModel(topic_id=topic.topic_id, text=raw_text, year=year, marks=marks)
            created.append(question)

        if created:
            self.question_repo.bulk_insert(created)

        self._refresh_weightage(subject_id)
        self._mark_repeated(subject_id)
        return created

    def _get_known_topic_names(self, subject_id: str) -> list[str]:
        """
        Returns the topic names already known for this subject (typically
        populated by uploading a syllabus first via SyllabusParserService).
        If no topics exist yet, returns an empty list and the classifier
        falls back to its own default behavior (e.g. KeywordClassifier's
        rules.json, or NLPClassifier's previously configured topics).
        """
        topics = self.topic_repo.get_by_subject(subject_id)
        return [t.topic_name for t in topics]

    def _extract_questions(self, text: str) -> list[tuple[str, int]]:
        """
        Extract questions from text where:
        - Question number is on its own line (e.g., "1.")
        - Question text spans multiple lines
        - K-Level and CO metadata lines follow (e.g., "K2 CO1 1.1.1") — skipped
        """
        questions: list[tuple[str, int]] = []
        current_lines: list[str] = []

        def flush():
            if current_lines:
                # Join lines and remove K-Level/CO metadata from the end
                joined = " ".join(current_lines).strip()
                # Remove K-Level/CO/PI lines (format: K[1-5] CO[0-9]+ [0-9.]+)
                joined = re.sub(r'\s+K[1-5]\s+CO\d+\s+[\d.]+\s*$', '', joined, flags=re.IGNORECASE)
                joined = joined.strip()
                if joined:
                    marks = self._extract_marks(joined)
                    questions.append((joined, marks))

        for line in text.splitlines():
            match = QUESTION_START_RE.match(line)
            if match:
                flush()
                # Question number found; collect the text that follows (if any on same line)
                text_after_number = match.group(2).strip()
                current_lines = [text_after_number] if text_after_number else []
            elif current_lines:
                # Skip metadata lines (K-level, CO, and program indicator)
                stripped = line.strip()
                if stripped and not re.match(r'^K[1-5]\s+CO\d+', stripped, re.IGNORECASE):
                    current_lines.append(stripped)
            # If current_lines is empty and we haven't matched a question start,
            # skip the line (could be header, footer, etc.)
        
        flush()
        return [(q, m) for q, m in questions if q]

    def _extract_marks(self, text: str) -> int:
        match = re.search(r"\[(\d{1,3})\s*(?:marks|m)?\]", text, re.IGNORECASE)
        if match:
            return int(match.group(1))
        return 0

    def classify_topic(self, question: str) -> str:
        return self.classifier.classify(question)

    def compute_weightage(self, subject_id: str) -> list[dict]:
        topics = self.topic_repo.get_by_subject(subject_id)
        counts = self.question_repo.count_by_topic()
        total = sum(counts.get(t.topic_id, 0) for t in topics) or 1

        results = []
        for topic in topics:
            freq = counts.get(topic.topic_id, 0)
            score = round(freq / total, 4)
            self.topic_repo.update_weightage(topic.topic_id, frequency=freq, score=score)
            results.append({
                "topic_id": topic.topic_id,
                "topic_name": topic.topic_name,
                "frequency": freq,
                "weightage_score": score,
            })
        return sorted(results, key=lambda r: r["weightage_score"], reverse=True)

    def _refresh_weightage(self, subject_id: str) -> None:
        self.compute_weightage(subject_id)

    def detect_repeated(self, subject_id: str) -> list[QuestionModel]:
        questions = self.question_repo.get_by_subject(subject_id)
        seen: dict[str, QuestionModel] = {}
        repeated: list[QuestionModel] = []

        for q in questions:
            key = self._normalize_for_dedup(q.text)
            if key in seen:
                q.flag_as_repeated()
                if not seen[key].is_repeated:
                    seen[key].flag_as_repeated()
                    repeated.append(seen[key])
                repeated.append(q)
            else:
                seen[key] = q

        return repeated

    def _mark_repeated(self, subject_id: str) -> None:
        self.detect_repeated(subject_id)
        self.question_repo.session.commit()

    def _normalize_for_dedup(self, text: str) -> str:
        normalized = re.sub(r"[^a-z0-9\s]", "", text.lower())
        return re.sub(r"\s+", " ", normalized).strip()
