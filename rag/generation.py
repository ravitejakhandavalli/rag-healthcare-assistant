"""Answer generation utilities for the RAG pipeline."""


def generate_answer(question: str, contexts: list[str]) -> str:
    """Generate a placeholder answer from retrieved contexts."""
    if not contexts:
        return "I do not have enough context to answer that question."
    return f"Question: {question.strip()}\nContext: {' '.join(contexts)}"
