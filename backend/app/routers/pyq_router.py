"""
PYQRouter — PYQ upload, question bank browsing, weightage analytics,
repeated-question reports.

Subjects are identified by name (e.g. "Operating Systems") rather than by
internal ID, since students don't know or remember generated subject IDs.
The router resolves subject_name -> subject_id internally via
TopicRepository.get_subject_by_name().
"""
import os
import shutil

from fastapi import Depends, HTTPException, UploadFile, File, Query, status

from app.routers.base_router import BaseRouter
from app.schemas.pyq_schemas import QuestionResponse, TopicResponse
from app.services.pyq_analysis_service import PYQAnalysisService
from app.repositories.topic_repository import TopicRepository
from app.repositories.question_repository import QuestionRepository
from app.core.dependencies import (
    get_pyq_analysis_service,
    get_topic_repository,
    get_question_repository,
    get_current_user,
)
from app.core.config import get_settings
from app.models.student import StudentModel


class PYQRouter(BaseRouter):
    def __init__(self):
        super().__init__(prefix="/pyq", tags=["PYQ Analysis"])

    def register_routes(self) -> None:
        self.router.add_api_route(
            "/upload", self.upload_pyq, methods=["POST"],
            response_model=list[QuestionResponse], status_code=status.HTTP_201_CREATED,
        )
        self.router.add_api_route(
            "/questions", self.get_questions, methods=["GET"], response_model=list[QuestionResponse],
        )
        self.router.add_api_route(
            "/weightage", self.get_weightage, methods=["GET"], response_model=list[TopicResponse],
        )
        self.router.add_api_route(
            "/repeated", self.get_repeated, methods=["GET"], response_model=list[QuestionResponse],
        )

    def _resolve_subject_id(self, subject_name: str, topic_repo: TopicRepository) -> str:
        subject = topic_repo.get_subject_by_name(subject_name)
        if subject is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=(
                    f"Subject '{subject_name}' not found. Upload a syllabus for this "
                    "subject first via POST /syllabus/upload."
                ),
            )
        return subject.subject_id

    def upload_pyq(
        self,
        subject_name: str,
        year: int,
        file: UploadFile = File(...),
        current_user: StudentModel = Depends(get_current_user),
        pyq_service: PYQAnalysisService = Depends(get_pyq_analysis_service),
        topic_repo: TopicRepository = Depends(get_topic_repository),
    ) -> list[QuestionResponse]:
        ext = (file.filename or "").rsplit(".", 1)[-1].lower()
        if ext not in {"pdf", "png", "jpg", "jpeg"}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type '.{ext}' for PYQ upload.",
            )

        subject_id = self._resolve_subject_id(subject_name, topic_repo)

        settings = get_settings()
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(settings.UPLOAD_DIR, f"pyq_{subject_id}_{year}_{file.filename}")
        with open(file_path, "wb") as out_file:
            shutil.copyfileobj(file.file, out_file)

        questions = pyq_service.process_pyq(file_path=file_path, year=year, subject_id=subject_id)
        return [QuestionResponse.model_validate(q) for q in questions]

    def get_questions(
        self,
        subject_name: str | None = Query(default=None),
        topic_id: str | None = Query(default=None),
        year: int | None = Query(default=None),
        keyword: str | None = Query(default=None),
        current_user: StudentModel = Depends(get_current_user),
        question_repo: QuestionRepository = Depends(get_question_repository),
        topic_repo: TopicRepository = Depends(get_topic_repository),
    ) -> list[QuestionResponse]:
        if subject_name and not topic_id:
            subject_id = self._resolve_subject_id(subject_name, topic_repo)
            questions = question_repo.get_by_subject(subject_id)
            if year:
                questions = [q for q in questions if q.year == year]
            if keyword:
                questions = [q for q in questions if keyword.lower() in q.text.lower()]
        else:
            questions = question_repo.search(topic_id=topic_id, year=year, keyword=keyword)
        return [QuestionResponse.model_validate(q) for q in questions]

    def get_weightage(
        self,
        subject_name: str = Query(...),
        current_user: StudentModel = Depends(get_current_user),
        pyq_service: PYQAnalysisService = Depends(get_pyq_analysis_service),
        topic_repo: TopicRepository = Depends(get_topic_repository),
    ) -> list[TopicResponse]:
        subject_id = self._resolve_subject_id(subject_name, topic_repo)
        pyq_service.compute_weightage(subject_id)
        topics = topic_repo.get_by_subject(subject_id)
        return [TopicResponse.model_validate(t) for t in topics]

    def get_repeated(
        self,
        subject_name: str = Query(...),
        current_user: StudentModel = Depends(get_current_user),
        question_repo: QuestionRepository = Depends(get_question_repository),
        topic_repo: TopicRepository = Depends(get_topic_repository),
    ) -> list[QuestionResponse]:
        subject_id = self._resolve_subject_id(subject_name, topic_repo)
        questions = question_repo.get_repeated(subject_id=subject_id)
        return [QuestionResponse.model_validate(q) for q in questions]


pyq_router = PYQRouter().router
