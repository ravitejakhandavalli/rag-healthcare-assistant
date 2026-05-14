"""Hybrid retrieval use case for the RAG engine."""

from rag.config import RagSettings, load_settings
from rag.embeddings import OpenAIEmbeddingProvider
from rag.logging import log_event
from rag.retry import retry
from rag.schemas import RetrievedChunk
from rag.vector_store import PgVectorStore


class RetrievalService:
    def __init__(
        self,
        settings: RagSettings | None = None,
        vector_store: PgVectorStore | None = None,
        embedding_provider: OpenAIEmbeddingProvider | None = None,
    ) -> None:
        self._settings = settings or load_settings()
        self._vector_store = vector_store or PgVectorStore(self._settings)
        self._embedding_provider = embedding_provider or OpenAIEmbeddingProvider(self._settings)

    def retrieve(self, question: str, limit: int | None = None) -> list[RetrievedChunk]:
        normalized = question.strip()
        if not normalized:
            return []

        embedding = retry(
            "rag.embed_query",
            self._settings.retry_attempts,
            self._settings.retry_backoff_seconds,
            lambda: self._embedding_provider.embed_query(normalized),
        )
        results = retry(
            "rag.hybrid_search",
            self._settings.retry_attempts,
            self._settings.retry_backoff_seconds,
            lambda: self._vector_store.hybrid_search(
                question=normalized,
                embedding=embedding,
                limit=limit or self._settings.retrieval_limit,
            ),
        )
        log_event("rag.retrieved", results=len(results), question_length=len(normalized))
        return results


def retrieve_context(question: str, limit: int | None = None) -> list[RetrievedChunk]:
    """Stable function entry point for future Spring Boot integration."""
    return RetrievalService().retrieve(question=question, limit=limit)
