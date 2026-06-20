"""
PlainTextExtractor — reads raw text files directly. Used for syllabus
uploads that are plain .txt rather than PDF.
"""
import os

from app.interfaces.text_extractor import ITextExtractor


class PlainTextExtractor(ITextExtractor):
    def __init__(self):
        self._supported = ["txt"]

    def extract(self, path: str) -> str:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    def can_handle(self, file_type: str) -> bool:
        return file_type.lower().lstrip(".") in self._supported

    def get_supported_types(self) -> list[str]:
        return list(self._supported)

    def validate_file(self, path: str) -> bool:
        return os.path.exists(path) and os.path.getsize(path) > 0
