"""
PDFExtractor — extracts text from digitally-authored PDF / PPT files using PyMuPDF.
"""
import os

from app.interfaces.text_extractor import ITextExtractor


class PDFExtractor(ITextExtractor):
    def __init__(self, dpi: int = 150):
        self._dpi = dpi
        self._supported = ["pdf"]
        self._max_file_mb = 50

    def extract(self, path: str) -> str:
        import fitz  # PyMuPDF

        doc = fitz.open(path)
        texts = [self._extract_page(page) for page in doc]
        doc.close()
        return self._clean_text("\n".join(texts))

    def can_handle(self, file_type: str) -> bool:
        return file_type.lower().lstrip(".") in self._supported

    def get_supported_types(self) -> list[str]:
        return list(self._supported)

    def validate_file(self, path: str) -> bool:
        if not os.path.exists(path):
            return False
        size_mb = os.path.getsize(path) / (1024 * 1024)
        if size_mb > self._max_file_mb:
            return False
        return self._is_text_layer_present(path)

    def _extract_page(self, page) -> str:
        return page.get_text()

    def _clean_text(self, raw: str) -> str:
        lines = [line.strip() for line in raw.splitlines()]
        lines = [line for line in lines if line]
        return "\n".join(lines)

    def _is_text_layer_present(self, path: str) -> bool:
        import fitz

        try:
            doc = fitz.open(path)
            has_text = any(page.get_text().strip() for page in doc[: min(3, doc.page_count)])
            doc.close()
            return has_text or doc.page_count == 0
        except Exception:
            return False
