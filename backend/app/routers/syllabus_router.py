"""
SyllabusRouter — upload a syllabus document to automatically populate a
subject's topics and sub-topics, replacing the need for hardcoded topic
lists. Subjects are identified by name (not ID) for user convenience.
"""
import os
import shutil

from fastapi import Depends, HTTPException, UploadFile, File, status

from app.routers.base_router import BaseRouter
from app.schemas.pyq_schemas import TopicResponse
from app.services.syllabus_parser_service import SyllabusParserService, SyllabusParsingError
from app.core.dependencies import get_syllabus_parser_service, get_current_user
from app.core.config import get_settings
from app.models.student import StudentModel


class SyllabusRouter(BaseRouter):
    def __init__(self):
        super().__init__(prefix="/syllabus", tags=["Syllabus"])

    def register_routes(self) -> None:
        self.router.add_api_route(
            "/upload", self.upload_syllabus, methods=["POST"],
            response_model=list[TopicResponse], status_code=status.HTTP_201_CREATED,
        )

    def upload_syllabus(
        self,
        subject_name: str,
        file: UploadFile = File(...),
        current_user: StudentModel = Depends(get_current_user),
        syllabus_service: SyllabusParserService = Depends(get_syllabus_parser_service),
    ) -> list[TopicResponse]:
        ext = (file.filename or "").rsplit(".", 1)[-1].lower()
        if ext not in {"pdf", "txt"}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type '.{ext}' for syllabus upload. Use PDF or TXT.",
            )

        settings = get_settings()
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(settings.UPLOAD_DIR, f"syllabus_{subject_name}_{file.filename}")
        with open(file_path, "wb") as out_file:
            shutil.copyfileobj(file.file, out_file)

        try:
            topics = syllabus_service.process_syllabus(
                file_path=file_path, file_type=ext, subject_name=subject_name.strip()
            )
        except SyllabusParsingError as exc:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

        return [TopicResponse.model_validate(t) for t in topics]


syllabus_router = SyllabusRouter().router
