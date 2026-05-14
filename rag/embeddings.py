"""Embedding provider using LangChain and OpenAI."""

from rag.config import RagSettings


class OpenAIEmbeddingProvider:
    def __init__(self, settings: RagSettings) -> None:
        self._settings = settings
        self._client = None

    def _embeddings(self):
        if self._client is None:
            try:
                from langchain_openai import OpenAIEmbeddings
            except ImportError:
                from langchain.embeddings import OpenAIEmbeddings

            self._client = OpenAIEmbeddings(
                model=self._settings.embedding_model,
                openai_api_key=self._settings.openai_api_key,
            )
        return self._client

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._embeddings().embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        return self._embeddings().embed_query(text)
