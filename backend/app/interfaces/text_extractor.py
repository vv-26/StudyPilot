"""
ITextExtractor — strategy interface for document text extraction.
Implemented by PDFExtractor and OCRExtractor.
"""
from abc import ABC, abstractmethod


class ITextExtractor(ABC):
    """Contract for any class capable of extracting text from a document."""

    @abstractmethod
    def extract(self, path: str) -> str:
        """Extract and return all textual content from the file at `path`."""
        raise NotImplementedError

    @abstractmethod
    def can_handle(self, file_type: str) -> bool:
        """Return True if this extractor supports the given file extension/type."""
        raise NotImplementedError

    @abstractmethod
    def get_supported_types(self) -> list[str]:
        """Return the list of file extensions this extractor supports."""
        raise NotImplementedError

    @abstractmethod
    def validate_file(self, path: str) -> bool:
        """Return True if the file at `path` is readable and well-formed."""
        raise NotImplementedError
