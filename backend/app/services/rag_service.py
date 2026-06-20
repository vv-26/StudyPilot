"""
RAGService — Retrieval-Augmented Generation for the AI Doubt Solving Engine.
"""
from app.infrastructure.vector_store import VectorStore
from app.infrastructure.embedding_engine import EmbeddingEngine
from app.infrastructure.llm.base_llm_client import BaseLLMClient
from app.services.base_service import BaseService
from app.services.chat_history_service import ChatHistoryService


SYSTEM_PROMPT = (
    "You are StudyPilot's academic assistant. Answer the student's question "
    "using ONLY the provided context from their uploaded study materials. "
    "If the context does not contain enough information, say so honestly. "
    "Be concise and exam-focused."
)


class RAGService(BaseService):
    def __init__(
        self,
        vector_store: VectorStore,
        llm_client: BaseLLMClient,
        embedding_engine: EmbeddingEngine,
        chat_history_service: ChatHistoryService,
        top_k: int = 5,
    ):
        super().__init__()
        self.vector_store = vector_store
        self.llm_client = llm_client
        self.embedding_engine = embedding_engine
        self.chat_history = chat_history_service
        self.top_k = top_k
        self.system_prompt = SYSTEM_PROMPT

    def answer_query(self, query: str, session_id: str) -> dict:
        context = self._retrieve_context(query)
        prompt = self._build_prompt(query, context)

        # Persist user's message
        self.chat_history.append_message(session_id, "user", query)

        answer = self._call_llm(prompt)

        sources = [
            {
                "document_name": item["metadata"].get("document_id", "unknown"),
                "excerpt": (item["document"] or "")[:280],
                "score": 1.0 - (item["distance"] or 0.0) if item["distance"] is not None else None,
            }
            for item in context
        ]

        return self.chat_history.append_message(session_id, "assistant", answer, sources=sources)

    def _retrieve_context(self, query: str) -> list[dict]:
        embedding = self.embedding_engine.embed_text(query)
        return self.vector_store.query(embedding, n_results=self.top_k)

    def _build_prompt(self, query: str, context: list[dict]) -> str:
        context_blocks = "\n\n".join(
            f"[Source {i + 1}]\n{item['document']}" for i, item in enumerate(context)
        )
        return (
            f"Context from study materials:\n{context_blocks}\n\n"
            f"Student question: {query}\n\n"
            "Answer the question using the context above."
        )

    def _call_llm(self, prompt: str) -> str:
        return self.llm_client.complete(prompt, system=self.system_prompt)
