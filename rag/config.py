"""Configuration for the standalone Python RAG engine."""

from dataclasses import dataclass
import os


@dataclass(frozen=True)
class RagSettings:
    database_url: str
    redis_url: str
    openai_api_key: str | None
    embedding_model: str
    generation_model: str
    chunk_size: int
    chunk_overlap: int
    retrieval_limit: int
    cache_ttl_seconds: int
    retry_attempts: int
    retry_backoff_seconds: float


def load_settings() -> RagSettings:
    return RagSettings(
        database_url=os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/healthcare_rag"),
        redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        openai_api_key=os.getenv("OPENAI_API_KEY") or None,
        embedding_model=os.getenv("RAG_EMBEDDING_MODEL", "text-embedding-3-small"),
        generation_model=os.getenv("RAG_GENERATION_MODEL", "gpt-4o-mini"),
        chunk_size=int(os.getenv("RAG_CHUNK_SIZE", "500")),
        chunk_overlap=int(os.getenv("RAG_CHUNK_OVERLAP", "100")),
        retrieval_limit=int(os.getenv("RAG_RETRIEVAL_LIMIT", "6")),
        cache_ttl_seconds=int(os.getenv("RAG_CACHE_TTL_SECONDS", "900")),
        retry_attempts=int(os.getenv("RAG_RETRY_ATTEMPTS", "3")),
        retry_backoff_seconds=float(os.getenv("RAG_RETRY_BACKOFF_SECONDS", "0.4")),
    )
