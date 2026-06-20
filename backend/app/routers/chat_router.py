"""
ChatRouter — AI Doubt Solving Engine endpoints (RAG-based Q&A).
"""
from fastapi import Depends, HTTPException, status

from app.routers.base_router import BaseRouter
from app.schemas.chat_schemas import QuerySchema, ChatResponse, SourceRef
from app.services.rag_service import RAGService
from app.services.chat_history_service import ChatHistoryService
from app.core.dependencies import get_rag_service, get_chat_history_service, get_current_user
from app.models.student import StudentModel


class ChatRouter(BaseRouter):
    def __init__(self):
        super().__init__(prefix="/chat", tags=["AI Doubt Solving"])

    def register_routes(self) -> None:
        self.router.add_api_route(
            "/query", self.query, methods=["POST"], response_model=ChatResponse,
        )
        self.router.add_api_route(
            "/history/{session_id}", self.history, methods=["GET"], response_model=list[ChatResponse],
        )
        self.router.add_api_route(
            "/history/{session_id}", self.clear, methods=["DELETE"], status_code=status.HTTP_204_NO_CONTENT,
        )

    def query(
        self,
        body: QuerySchema,
        current_user: StudentModel = Depends(get_current_user),
        rag_service: RAGService = Depends(get_rag_service),
        chat_history: ChatHistoryService = Depends(get_chat_history_service),
    ) -> ChatResponse:
        session_id = body.session_id or chat_history.create_session()
        message = rag_service.answer_query(query=body.query, session_id=session_id)
        return ChatResponse(
            id=message["id"],
            role=message["role"],
            content=message["content"],
            sources=[SourceRef(**s) for s in message["sources"]],
            timestamp=message["timestamp"],
            session_id=message["session_id"],
        )

    def history(
        self,
        session_id: str,
        current_user: StudentModel = Depends(get_current_user),
        chat_history: ChatHistoryService = Depends(get_chat_history_service),
    ) -> list[ChatResponse]:
        messages = chat_history.get_history(session_id)
        if not messages:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found.")
        return [
            ChatResponse(
                id=m["id"], role=m["role"], content=m["content"],
                sources=[SourceRef(**s) for s in m["sources"]],
                timestamp=m["timestamp"], session_id=m["session_id"],
            )
            for m in messages
        ]

    def clear(
        self,
        session_id: str,
        current_user: StudentModel = Depends(get_current_user),
        chat_history: ChatHistoryService = Depends(get_chat_history_service),
    ) -> None:
        chat_history.clear_history(session_id)
        return None


chat_router = ChatRouter().router
