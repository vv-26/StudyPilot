"""
Dependency injection composition root.

This module wires concrete implementations to the abstractions that
services depend on (DIP). FastAPI's `Depends()` system is used so each
request gets correctly-scoped instances (e.g. a fresh DB session).
"""
from functools import lru_cache

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.config import get_settings, Settings
from app.core.database import get_db

from app.repositories.user_repository import UserRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.question_repository import QuestionRepository
from app.repositories.study_plan_repository import StudyPlanRepository
from app.repositories.topic_repository import TopicRepository

from app.infrastructure.jwt_handler import JWTHandler
from app.infrastructure.embedding_engine import EmbeddingEngine
from app.infrastructure.vector_store import VectorStore
from app.infrastructure.llm.base_llm_client import BaseLLMClient
from app.infrastructure.llm.gemini_client import GeminiClient
from app.infrastructure.llm.anthropic_client import AnthropicClient
from app.infrastructure.extractors.pdf_extractor import PDFExtractor
from app.infrastructure.extractors.ocr_extractor import OCRExtractor
from app.infrastructure.extractors.text_extractor import PlainTextExtractor
from app.infrastructure.classifiers.keyword_classifier import KeywordClassifier
from app.infrastructure.classifiers.nlp_classifier import NLPClassifier

from app.services.auth_service import AuthService, AuthError
from app.services.document_processing_service import DocumentProcessingService
from app.services.rag_service import RAGService
from app.services.chat_history_service import ChatHistoryService
from app.services.pyq_analysis_service import PYQAnalysisService
from app.services.study_planner_service import StudyPlannerService
from app.services.plan_progress_tracker import PlanProgressTracker
from app.services.syllabus_parser_service import SyllabusParserService

from app.models.student import StudentModel


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ---------------------------------------------------------------------------
# Singletons (stateless infrastructure objects safe to share across requests)
# ---------------------------------------------------------------------------

@lru_cache
def get_jwt_handler() -> JWTHandler:
    settings = get_settings()
    return JWTHandler(
        secret=settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
        expiry_minutes=settings.JWT_EXPIRY_MINUTES,
    )


@lru_cache
def get_embedding_engine() -> EmbeddingEngine:
    settings = get_settings()
    return EmbeddingEngine(model_name=settings.EMBEDDING_MODEL_NAME)


@lru_cache
def get_vector_store() -> VectorStore:
    settings = get_settings()
    return VectorStore(
        collection_name=settings.CHROMA_COLLECTION_NAME,
        persist_dir=settings.CHROMA_PERSIST_DIR,
    )


@lru_cache
def get_llm_client() -> BaseLLMClient:
    """
    Returns the configured BaseLLMClient implementation. Swapping
    LLM_PROVIDER in settings swaps the implementation with zero changes
    to RAGService (OCP/DIP).
    """
    settings = get_settings()
    if settings.LLM_PROVIDER == "gemini":
        return GeminiClient(
            api_key=settings.LLM_API_KEY,
            model=settings.LLM_MODEL,
            base_url=settings.LLM_BASE_URL,
            max_tokens=settings.LLM_MAX_TOKENS,
            temperature=settings.LLM_TEMPERATURE,
        )
    return AnthropicClient(
        api_key=settings.LLM_API_KEY,
        model=settings.LLM_MODEL,
        base_url=settings.LLM_BASE_URL,
        max_tokens=settings.LLM_MAX_TOKENS,
        temperature=settings.LLM_TEMPERATURE,
    )


@lru_cache
def get_chat_history_service() -> ChatHistoryService:
    return ChatHistoryService()


@lru_cache
def get_pdf_extractor() -> PDFExtractor:
    return PDFExtractor()


@lru_cache
def get_text_extractor() -> PlainTextExtractor:
    return PlainTextExtractor()


@lru_cache
def get_ocr_extractor() -> OCRExtractor:
    settings = get_settings()
    return OCRExtractor(lang=settings.OCR_LANG)


@lru_cache
def get_classifier():
    """
    Returns the configured IClassifier implementation. Swapping
    CLASSIFIER_MODE in settings swaps the implementation with zero
    changes to PYQAnalysisService (OCP/DIP in action).

    The classifier starts with no fixed topic list — PYQAnalysisService
    calls classifier.update_topics() with the subject's syllabus-derived
    topics (see SyllabusParserService) before classifying each PYQ upload.
    """
    settings = get_settings()
    if settings.CLASSIFIER_MODE == "nlp":
        return NLPClassifier(model_name=settings.NLP_CLASSIFIER_MODEL, topics=[])
    return KeywordClassifier(rules_path="app/infrastructure/classifiers/rules.json")


# ---------------------------------------------------------------------------
# Repositories (per-request, depend on DB session)
# ---------------------------------------------------------------------------

def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_document_repository(db: Session = Depends(get_db)) -> DocumentRepository:
    return DocumentRepository(db)


def get_question_repository(db: Session = Depends(get_db)) -> QuestionRepository:
    return QuestionRepository(db)


def get_study_plan_repository(db: Session = Depends(get_db)) -> StudyPlanRepository:
    return StudyPlanRepository(db)


def get_topic_repository(db: Session = Depends(get_db)) -> TopicRepository:
    return TopicRepository(db)


# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------

def get_auth_service(
    user_repo: UserRepository = Depends(get_user_repository),
    jwt_handler: JWTHandler = Depends(get_jwt_handler),
) -> AuthService:
    return AuthService(user_repo, jwt_handler)


def get_document_processing_service(
    doc_repo: DocumentRepository = Depends(get_document_repository),
    embedding_engine: EmbeddingEngine = Depends(get_embedding_engine),
    vector_store: VectorStore = Depends(get_vector_store),
    pdf_extractor: PDFExtractor = Depends(get_pdf_extractor),
    ocr_extractor: OCRExtractor = Depends(get_ocr_extractor),
) -> DocumentProcessingService:
    settings = get_settings()
    # Order matters: PDFExtractor is tried first (digital PDFs), falling
    # back to OCRExtractor for scanned documents/images.
    return DocumentProcessingService(
        doc_repo=doc_repo,
        embedding_engine=embedding_engine,
        vector_store=vector_store,
        extractors=[pdf_extractor, ocr_extractor],
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
    )


def get_rag_service(
    vector_store: VectorStore = Depends(get_vector_store),
    llm_client: BaseLLMClient = Depends(get_llm_client),
    embedding_engine: EmbeddingEngine = Depends(get_embedding_engine),
    chat_history: ChatHistoryService = Depends(get_chat_history_service),
) -> RAGService:
    settings = get_settings()
    return RAGService(
        vector_store=vector_store,
        llm_client=llm_client,
        embedding_engine=embedding_engine,
        chat_history_service=chat_history,
        top_k=settings.RAG_TOP_K,
    )


def get_pyq_analysis_service(
    question_repo: QuestionRepository = Depends(get_question_repository),
    topic_repo: TopicRepository = Depends(get_topic_repository),
    ocr_extractor: OCRExtractor = Depends(get_ocr_extractor),
    pdf_extractor: PDFExtractor = Depends(get_pdf_extractor),
    classifier=Depends(get_classifier),
) -> PYQAnalysisService:
    return PYQAnalysisService(
        ocr_extractor=ocr_extractor,
        pdf_extractor=pdf_extractor,
        question_repo=question_repo,
        topic_repo=topic_repo,
        classifier=classifier,
    )


def get_syllabus_parser_service(
    topic_repo: TopicRepository = Depends(get_topic_repository),
    pdf_extractor: PDFExtractor = Depends(get_pdf_extractor),
    text_extractor: PlainTextExtractor = Depends(get_text_extractor),
    llm_client: BaseLLMClient = Depends(get_llm_client),
) -> SyllabusParserService:
    return SyllabusParserService(
        extractors=[pdf_extractor, text_extractor],
        llm_client=llm_client,
        topic_repo=topic_repo,
    )


def get_progress_tracker(
    plan_repo: StudyPlanRepository = Depends(get_study_plan_repository),
) -> PlanProgressTracker:
    return PlanProgressTracker(plan_repo)


def get_study_planner_service(
    plan_repo: StudyPlanRepository = Depends(get_study_plan_repository),
    topic_repo: TopicRepository = Depends(get_topic_repository),
    progress_tracker: PlanProgressTracker = Depends(get_progress_tracker),
) -> StudyPlannerService:
    return StudyPlannerService(plan_repo, topic_repo, progress_tracker)


# ---------------------------------------------------------------------------
# Auth dependency — resolves the current user from the Bearer token
# ---------------------------------------------------------------------------

def get_current_user(
    token: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service),
    user_repo: UserRepository = Depends(get_user_repository),
) -> StudentModel:
    try:
        student_id = auth_service.verify_token(token)
    except AuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc

    user = user_repo.get_by_id(student_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found.")
    return user
