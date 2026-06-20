from app.routers.auth_router import auth_router
from app.routers.document_router import document_router
from app.routers.chat_router import chat_router
from app.routers.pyq_router import pyq_router
from app.routers.study_plan_router import study_plan_router
from app.routers.syllabus_router import syllabus_router

__all__ = [
    "auth_router",
    "document_router",
    "chat_router",
    "pyq_router",
    "study_plan_router",
    "syllabus_router",
]
