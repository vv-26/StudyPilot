"""
OCRExtractor — extracts text from scanned/image-based documents (and
image-only PDFs) via OCRProcessor.
"""
import os

from app.interfaces.text_extractor import ITextExtractor
from app.infrastructure.ocr_processor import OCRProcessor


class OCRExtractor(ITextExtractor):
    def __init__(self, lang: str = "eng", dpi: int = 300):
        self._lang = lang
        self._dpi = dpi
        self._tesseract_config = "--psm 3"
        self._supported = ["pdf", "png", "jpg", "jpeg", "tiff", "bmp"]
        self._confidence_threshold = 0.4
        self._ocr = OCRProcessor(lang=lang)

    def extract(self, path: str) -> str:
        ext = self._get_extension(path)
        if ext == "pdf":
            pages = self._pdf_to_images(path)
            texts = [self._run_tesseract(self._preprocess(p)) for p in pages]
            return self._merge_pages(texts)
        from PIL import Image
        img = self._preprocess(Image.open(path))
        return self._run_tesseract(img)

    def can_handle(self, file_type: str) -> bool:
        return file_type.lower().lstrip(".") in self._supported

    def get_supported_types(self) -> list[str]:
        return list(self._supported)

    def validate_file(self, path: str) -> bool:
        return os.path.exists(path) and os.path.getsize(path) > 0

    def _pdf_to_images(self, path: str) -> list:
        from pdf2image import convert_from_path
        return convert_from_path(path, dpi=self._dpi)

    def _preprocess(self, img):
        return img.convert("L")

    def _run_tesseract(self, img) -> str:
        import pytesseract
        return pytesseract.image_to_string(img, lang=self._lang, config=self._tesseract_config)

    def _get_confidence(self, img) -> float:
        import pytesseract
        data = pytesseract.image_to_data(img, lang=self._lang, output_type=pytesseract.Output.DICT)
        confidences = [int(c) for c in data.get("conf", []) if c not in ("-1", -1)]
        if not confidences:
            return 0.0
        return (sum(confidences) / len(confidences)) / 100.0

    def _merge_pages(self, pages: list[str]) -> str:
        return "\n\n".join(p.strip() for p in pages if p.strip())

    def _get_extension(self, path: str) -> str:
        return os.path.splitext(path)[1].lower().lstrip(".")
