"""
DocumentRouter — document upload, listing, status checks, and deletion.
"""
import os
import shutil

from fastapi import Depends, HTTPException, UploadFile, File, BackgroundTasks, status

from app.routers.base_router import BaseRouter
from app.schemas.document_schemas import DocumentResponse, StatusResponse
from app.services.document_processing_service import DocumentProcessingService
from app.repositories.document_repository import DocumentRepository, DocumentMetaModel
from app.repositories.topic_repository import TopicRepository
from app.core.dependencies import (
    get_document_processing_service,
    get_document_repository,
    get_topic_repository,
    get_current_user,
)
from app.core.config import get_settings
from app.models.student import StudentModel


ALLOWED_EXTENSIONS = {"pdf", "ppt", "pptx", "png", "jpg", "jpeg"}


class DocumentRouter(BaseRouter):
    def __init__(self):
        super().__init__(prefix="/documents", tags=["Documents"])

    def register_routes(self) -> None:
        self.router.add_api_route(
            "/upload", self.upload, methods=["POST"],
            response_model=DocumentResponse, status_code=status.HTTP_201_CREATED,
        )
        self.router.add_api_route(
            "", self.list_documents, methods=["GET"], response_model=list[DocumentResponse],
        )
        self.router.add_api_route(
            "/{doc_id}/status", self.get_status, methods=["GET"], response_model=StatusResponse,
        )
        self.router.add_api_route(
            "/{doc_id}", self.delete, methods=["DELETE"], status_code=status.HTTP_204_NO_CONTENT,
        )

    def upload(
        self,
        background_tasks: BackgroundTasks,
        file: UploadFile = File(...),
        subject_name: str | None = None,
        current_user: StudentModel = Depends(get_current_user),
        doc_repo: DocumentRepository = Depends(get_document_repository),
        doc_service: DocumentProcessingService = Depends(get_document_processing_service),
        topic_repo: TopicRepository = Depends(get_topic_repository),
    ) -> DocumentResponse:
        ext = (file.filename or "").rsplit(".", 1)[-1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type '.{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
            )

        settings = get_settings()
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

        # Notes can be uploaded before a syllabus exists, so the subject is
        # created on the fly if it isn't already known.
        subject_id = None
        if subject_name:
            subject = topic_repo.get_or_create_subject(subject_name.strip())
            subject_id = subject.subject_id

        doc = DocumentMetaModel(name=file.filename, file_type=ext, subject_id=subject_id, status="uploaded")
        doc_repo.create(doc)

        file_path = os.path.join(settings.UPLOAD_DIR, f"{doc.document_id}.{ext}")
        with open(file_path, "wb") as out_file:
            shutil.copyfileobj(file.file, out_file)
        doc.size_bytes = os.path.getsize(file_path)
        doc_repo.update(doc)

        background_tasks.add_task(doc_service.process_document, doc.document_id, file_path)

        return DocumentResponse.model_validate(doc)

    def list_documents(
        self,
        current_user: StudentModel = Depends(get_current_user),
        doc_repo: DocumentRepository = Depends(get_document_repository),
    ) -> list[DocumentResponse]:
        docs = doc_repo.get_all()
        return [DocumentResponse.model_validate(d) for d in docs]

    def get_status(
        self,
        doc_id: str,
        current_user: StudentModel = Depends(get_current_user),
        doc_repo: DocumentRepository = Depends(get_document_repository),
    ) -> StatusResponse:
        doc = doc_repo.get_by_id(doc_id)
        if doc is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")
        return StatusResponse(document_id=doc.document_id, status=doc.status, chunk_count=doc.chunk_count)

    def delete(
        self,
        doc_id: str,
        current_user: StudentModel = Depends(get_current_user),
        doc_repo: DocumentRepository = Depends(get_document_repository),
        doc_service: DocumentProcessingService = Depends(get_document_processing_service),
    ) -> None:
        doc = doc_repo.get_by_id(doc_id)
        if doc is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found.")

        doc_service.vector_store.delete_by_doc_id(doc_id)

        settings = get_settings()
        file_path = os.path.join(settings.UPLOAD_DIR, f"{doc.document_id}.{doc.file_type}")
        if os.path.exists(file_path):
            os.remove(file_path)

        doc_repo.delete(doc_id)
        return None


document_router = DocumentRouter().router
