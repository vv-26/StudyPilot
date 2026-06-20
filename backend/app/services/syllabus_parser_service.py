"""
SyllabusParserService — extracts a structured topic/sub-topic outline from
a syllabus document, so PYQ classification and study planning can use
real, subject-specific topics instead of a hardcoded list.
"""
import json
import re

from app.interfaces.text_extractor import ITextExtractor
from app.infrastructure.llm.base_llm_client import BaseLLMClient
from app.repositories.topic_repository import TopicRepository
from app.models.topic import TopicModel
from app.services.base_service import BaseService


SYLLABUS_SYSTEM_PROMPT = (
    "You are an assistant that extracts a syllabus outline. Given raw syllabus "
    "text, identify the main topics (units/modules) and, for each, the "
    "sub-topics covered. Respond ONLY with valid JSON in this exact shape, "
    "with no extra commentary or markdown fences:\n"
    '[{"topic": "Topic Name", "sub_topics": ["Sub-topic 1", "Sub-topic 2"]}, ...]'
)


class SyllabusParsingError(Exception):
    """Raised when a syllabus document cannot be parsed into a topic structure."""


class SyllabusParserService(BaseService):
    def __init__(
        self,
        extractors: list[ITextExtractor],
        llm_client: BaseLLMClient,
        topic_repo: TopicRepository,
    ):
        super().__init__()
        self.extractors = extractors
        self.llm_client = llm_client
        self.topic_repo = topic_repo

    def process_syllabus(self, file_path: str, file_type: str, subject_name: str) -> list[TopicModel]:
        """
        Extracts text from the syllabus file, asks the LLM to structure it
        into topics/sub-topics, then persists that structure for the given
        subject (creating the subject if it doesn't exist yet).
        """
        text = self._extract_text(file_path, file_type)
        structure = self._parse_structure(text)

        subject = self.topic_repo.get_or_create_subject(subject_name)
        return self.topic_repo.save_syllabus_structure(subject.subject_id, structure)

    def _extract_text(self, file_path: str, file_type: str) -> str:
        for extractor in self.extractors:
            if extractor.can_handle(file_type):
                return extractor.extract(file_path)
        raise SyllabusParsingError(f"No extractor available for file type '{file_type}'.")

    def _parse_structure(self, text: str) -> list[dict]:
        # Keep the prompt focused; very long syllabi are truncated to a
        # reasonable size for a single LLM call.
        truncated = text[:12000]
        prompt = f"Syllabus text:\n{truncated}\n\nExtract the topic/sub-topic outline as JSON."

        raw_response = self.llm_client.complete(prompt, system=SYLLABUS_SYSTEM_PROMPT)
        return self._safe_parse_json(raw_response)

    def _safe_parse_json(self, raw_response: str) -> list[dict]:
        cleaned = re.sub(r"^```json|```$", "", raw_response.strip(), flags=re.MULTILINE).strip()
        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise SyllabusParsingError(
                "Could not parse syllabus structure from the AI response."
            ) from exc

        if not isinstance(data, list):
            raise SyllabusParsingError("Unexpected syllabus structure format.")
        return data
