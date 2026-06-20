"""
ChatHistoryService — manages per-session chat history.
Split out from RAGService to satisfy Single Responsibility / Interface
Segregation: RAGService should not also be a session store.
"""
from datetime import datetime, timezone
from uuid import uuid4

from app.services.base_service import BaseService


class ChatHistoryService(BaseService):
    """
    In-memory chat history store, keyed by session_id.

    For production use this would be backed by Redis or a database table;
    the in-memory dict here keeps the example self-contained while
    preserving the same public contract.
    """

    def __init__(self):
        super().__init__()
        self._sessions: dict[str, list[dict]] = {}

    def get_history(self, session_id: str) -> list[dict]:
        return self._sessions.get(session_id, [])

    def append_message(self, session_id: str, role: str, content: str, sources: list[dict] | None = None) -> dict:
        message = {
            "id": str(uuid4()),
            "role": role,
            "content": content,
            "sources": sources or [],
            "timestamp": datetime.now(timezone.utc),
            "session_id": session_id,
        }
        self._sessions.setdefault(session_id, []).append(message)
        return message

    def clear_history(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    def create_session(self) -> str:
        session_id = str(uuid4())
        self._sessions[session_id] = []
        return session_id
