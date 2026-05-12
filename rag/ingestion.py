"""Document ingestion utilities for the RAG pipeline."""


def ingest_document(content: str) -> str:
    """Return normalized document content."""
    return content.strip()
