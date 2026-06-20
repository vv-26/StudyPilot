"""
VectorStore — wraps a ChromaDB collection for embedding storage and retrieval.
"""
from typing import Optional


class VectorStore:
    def __init__(self, collection_name: str, persist_dir: str):
        self.collection_name = collection_name
        self._persist_dir = persist_dir
        self._client = None
        self._collection = None

    def _ensure_client(self):
        if self._client is None:
            import chromadb
            self._client = chromadb.PersistentClient(path=self._persist_dir)
            self._collection = self._client.get_or_create_collection(name=self.collection_name)
        return self._collection

    @property
    def client(self):
        self._ensure_client()
        return self._client

    @property
    def collection(self):
        self._ensure_client()
        return self._collection

    def add_embeddings(
        self,
        ids: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
        documents: Optional[list[str]] = None,
    ) -> None:
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            metadatas=metadatas,
            documents=documents or [m.get("text", "") for m in metadatas],
        )

    def query(self, embedding: list[float], n_results: int = 5, filter: Optional[dict] = None) -> list[dict]:
        results = self.collection.query(
            query_embeddings=[embedding],
            n_results=n_results,
            where=filter or None,
        )
        output = []
        ids = results.get("ids", [[]])[0]
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]
        for i in range(len(ids)):
            output.append({
                "id": ids[i],
                "document": documents[i] if i < len(documents) else None,
                "metadata": metadatas[i] if i < len(metadatas) else {},
                "distance": distances[i] if i < len(distances) else None,
            })
        return output

    def delete_by_doc_id(self, doc_id: str) -> None:
        self.collection.delete(where={"document_id": doc_id})

    def count(self) -> int:
        return self.collection.count()
