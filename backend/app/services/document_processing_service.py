"""
DocumentProcessingService — handles document upload processing: text
extraction (via injected ITextExtractor strategies), chunking, and
embedding generation/storage.
"""
import os

from app.interfaces.text_extractor import ITextExtractor
from app.infrastructure.embedding_engine import EmbeddingEngine
from app.infrastructure.vector_store import VectorStore
from app.repositories.document_repository import DocumentRepository
from app.services.base_service import BaseService


class DocumentProcessingError(Exception):
    """Raised when a document cannot be processed."""


class DocumentProcessingService(BaseService):
    def __init__(
        self,
        doc_repo: DocumentRepository,
        embedding_engine: EmbeddingEngine,
        vector_store: VectorStore,
        extractors: list[ITextExtractor],
        chunk_size: int = 500,
        chunk_overlap: int = 50,
    ):
        super().__init__()
        self.doc_repo = doc_repo
        self.embedding_engine = embedding_engine
        self.vector_store = vector_store
        # DIP: depends on the ITextExtractor abstraction, not concrete
        # PDFExtractor/OCRExtractor classes. New formats only require a
        # new extractor appended to this list (OCP).
        self._extractors = extractors
        self.chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def process_document(self, doc_id: str, file_path: str) -> None:
        try:
            self.doc_repo.update_status(doc_id, "processing")
            file_type = os.path.splitext(file_path)[1].lstrip(".").lower()
            text = self.extract_text(file_path, file_type)
            chunks = self._chunk_text(text)
            self._generate_and_store_embeddings(chunks, doc_id)
            self.doc_repo.set_chunk_count(doc_id, len(chunks))
            self.doc_repo.update_status(doc_id, "ready")
        except Exception as exc:  # noqa: BLE001
            self.on_error(exc, context=f"process_document({doc_id})")
            self.doc_repo.update_status(doc_id, "failed")
            raise DocumentProcessingError(str(exc)) from exc

    def extract_text(self, file_path: str, file_type: str) -> str:
        for extractor in self._extractors:
            if extractor.can_handle(file_type) and extractor.validate_file(file_path):
                return extractor.extract(file_path)
        # Fall back to the first extractor that merely claims support,
        # even if validate_file failed (e.g. scanned PDFs that have no
        # text layer should go to the OCR extractor regardless).
        for extractor in self._extractors:
            if extractor.can_handle(file_type):
                return extractor.extract(file_path)
        raise DocumentProcessingError(f"No extractor available for file type '{file_type}'.")

    def _chunk_text(self, text: str) -> list[str]:
        words = text.split()
        if not words:
            return []
        chunks = []
        step = max(1, self.chunk_size - self._chunk_overlap)
        for start in range(0, len(words), step):
            chunk_words = words[start:start + self.chunk_size]
            if not chunk_words:
                continue
            chunks.append(" ".join(chunk_words))
            if start + self.chunk_size >= len(words):
                break
        return chunks

    def _generate_and_store_embeddings(self, chunks: list[str], doc_id: str) -> None:
        if not chunks:
            return
        embeddings = self.embedding_engine.embed_batch(chunks)
        ids = [f"{doc_id}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{"document_id": doc_id, "chunk_index": i, "text": chunk} for i, chunk in enumerate(chunks)]
        self.vector_store.add_embeddings(ids=ids, embeddings=embeddings, metadatas=metadatas, documents=chunks)

    def get_processing_status(self, doc_id: str) -> str:
        doc = self.doc_repo.get_by_id(doc_id)
        if doc is None:
            raise DocumentProcessingError(f"Document {doc_id} not found.")
        return doc.status
