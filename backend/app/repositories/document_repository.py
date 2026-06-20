"""
DocumentRepository — data access for uploaded-document metadata.

NOTE ON SCHEMA: The ER diagram does not include a dedicated "documents"
entity (knowledge base documents are represented implicitly through
SUBJECT -> TOPIC -> SUB-TOPIC and the vector store). To support the
Document & Knowledge Processing Engine (SRS 4.1) without diverging from
the provided ER diagram, document metadata is tracked in a lightweight
DocumentMetaModel (defined alongside this repository) which references a
SubjectModel. This keeps the ER-diagram-derived models untouched while
still satisfying FR-DKP-01..05.
"""
from typing import Optional

from sqlalchemy import String, ForeignKey, DateTime, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship, Session
from datetime import datetime, timezone

from app.core.database import Base
from app.models._helpers import generate_uuid
from app.repositories.base_repository import BaseRepository


class DocumentMetaModel(Base):
    """Metadata record for an uploaded study document."""

    __tablename__ = "documents"

    document_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    subject_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("subjects.subject_id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_type: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="uploaded")  # uploaded|processing|ready|failed
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    chunk_count: Mapped[int] = mapped_column(Integer, default=0)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    subject = relationship("SubjectModel")

    def __init__(self, name: str, file_type: str, subject_id: Optional[str] = None, **kw):
        super().__init__(name=name, file_type=file_type, subject_id=subject_id, **kw)

    def to_dict(self) -> dict:
        return {
            "document_id": self.document_id,
            "subject_id": self.subject_id,
            "name": self.name,
            "file_type": self.file_type,
            "status": self.status,
            "size_bytes": self.size_bytes,
            "chunk_count": self.chunk_count,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
        }


class DocumentRepository(BaseRepository[DocumentMetaModel]):
    model = DocumentMetaModel

    def __init__(self, session: Session):
        super().__init__(session)

    def get_by_subject(self, subject_id: str) -> list[DocumentMetaModel]:
        return (
            self.session.query(DocumentMetaModel)
            .filter(DocumentMetaModel.subject_id == subject_id)
            .all()
        )

    def update_status(self, document_id: str, status: str) -> None:
        doc = self.get_by_id(document_id)
        if doc is not None:
            doc.status = status
            self.session.commit()

    def set_chunk_count(self, document_id: str, count: int) -> None:
        doc = self.get_by_id(document_id)
        if doc is not None:
            doc.chunk_count = count
            self.session.commit()

    def search(self, status: Optional[str] = None, name_contains: Optional[str] = None) -> list[DocumentMetaModel]:
        query = self.session.query(DocumentMetaModel)
        if status:
            query = query.filter(DocumentMetaModel.status == status)
        if name_contains:
            query = query.filter(DocumentMetaModel.name.ilike(f"%{name_contains}%"))
        return query.all()
