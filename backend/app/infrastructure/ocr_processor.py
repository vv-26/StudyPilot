"""
OCRProcessor — wraps Tesseract OCR + pdf2image for extracting text from
scanned/image-based documents.
"""
import os


class OCRProcessor:
    def __init__(self, lang: str = "eng"):
        self.lang = lang
        self.config = "--psm 3"
        self.tesseract_cmd = os.environ.get("TESSERACT_CMD", "tesseract")

    def extract_from_image(self, image_path: str) -> str:
        import pytesseract
        from PIL import Image

        if self.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = self.tesseract_cmd

        img = Image.open(image_path)
        img = self._preprocess_pil(img)
        return pytesseract.image_to_string(img, lang=self.lang, config=self.config)

    def extract_from_pdf(self, pdf_path: str) -> str:
        from pdf2image import convert_from_path

        pages = convert_from_path(pdf_path, dpi=300)
        texts = []
        for page in pages:
            import pytesseract
            if self.tesseract_cmd:
                pytesseract.pytesseract.tesseract_cmd = self.tesseract_cmd
            page = self._preprocess_pil(page)
            texts.append(pytesseract.image_to_string(page, lang=self.lang, config=self.config))
        return "\n".join(texts)

    def _preprocess_pil(self, img):
        """Basic preprocessing: convert to grayscale to improve OCR accuracy."""
        return img.convert("L")

    def _preprocess_image(self, img):
        """Alias for ndarray-based preprocessing pipelines (OpenCV), if used."""
        import cv2
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return thresh

    def is_scanned(self, pdf_path: str) -> bool:
        """Heuristic: a PDF is considered 'scanned' if PyMuPDF extracts
        little to no selectable text from its first few pages."""
        import fitz  # PyMuPDF

        doc = fitz.open(pdf_path)
        text_len = 0
        for page in doc[: min(3, doc.page_count)]:
            text_len += len(page.get_text().strip())
        doc.close()
        return text_len < 20
