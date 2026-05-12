"""Retrieval utilities for the RAG pipeline."""


def retrieve_context(question: str) -> list[str]:
    """Return context snippets for a question."""
    return [question.strip()] if question.strip() else []
