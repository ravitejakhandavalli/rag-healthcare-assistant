"""Document ingestion use case for the RAG engine."""

import io
from pathlib import Path
from uuid import uuid4

try:
    from langchain_text_splitters import TokenTextSplitter
except ImportError:
    from langchain.text_splitter import TokenTextSplitter
import pdfplumber

from rag.config import RagSettings, load_settings
from rag.embeddings import OpenAIEmbeddingProvider
from rag.logging import log_event
from rag.retry import retry
from rag.schemas import ChunkRecord, DocumentInput
from rag.vector_store import PgVectorStore


class IngestionService:
    def __init__(
        self,
        settings: RagSettings | None = None,
        vector_store: PgVectorStore | None = None,
        embedding_provider: OpenAIEmbeddingProvider | None = None,
    ) -> None:
        self._settings = settings or load_settings()
        self._vector_store = vector_store or PgVectorStore(self._settings)
        self._embedding_provider = embedding_provider or OpenAIEmbeddingProvider(self._settings)
        self._splitter = TokenTextSplitter(
            chunk_size=self._settings.chunk_size,
            chunk_overlap=self._settings.chunk_overlap,
        )

    def ingest(self, document: DocumentInput) -> list[ChunkRecord]:
        normalized = document.content.strip()
        if not normalized:
            raise ValueError("document content cannot be empty")

        document_id = str(uuid4())
        chunks = [
            ChunkRecord(
                document_id=document_id,
                chunk_id=f"{document_id}:{index}",
                text=text,
                metadata={**document.metadata, "title": document.title, "source": document.source},
            )
            for index, text in enumerate(self._splitter.split_text(normalized))
        ]

        retry(
            "rag.ensure_schema",
            self._settings.retry_attempts,
            self._settings.retry_backoff_seconds,
            self._vector_store.ensure_schema,
        )
        embeddings = retry(
            "rag.embed_documents",
            self._settings.retry_attempts,
            self._settings.retry_backoff_seconds,
            lambda: self._embedding_provider.embed_documents([chunk.text for chunk in chunks]),
        )
        stored_count = retry(
            "rag.upsert_chunks",
            self._settings.retry_attempts,
            self._settings.retry_backoff_seconds,
            lambda: self._vector_store.upsert_chunks(chunks, embeddings),
        )
        log_event("rag.ingested", document_id=document_id, chunks=stored_count, title=document.title)
        return chunks

    def ingest_pdf_bytes(self, pdf_bytes: bytes, filename: str) -> list[ChunkRecord]:
        text, extracted = self._parse_pdf(pdf_bytes)
        document = DocumentInput(
            title=filename,
            content=text,
            source=filename,
            metadata=extracted,
        )
        return self.ingest(document)

    def ingest_pdf_file(self, file_path: str) -> list[ChunkRecord]:
        path = Path(file_path)
        with path.open("rb") as handle:
            payload = handle.read()
        return self.ingest_pdf_bytes(payload, path.name)

    def _parse_pdf(self, payload: bytes) -> tuple[str, dict]:
        pages: list[str] = []
        page_count = 0
        with pdfplumber.open(io.BytesIO(payload)) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                extracted_text = page.extract_text() or ""
                if extracted_text.strip():
                    pages.append(extracted_text.strip())

            raw_metadata = pdf.metadata or {}
            metadata = {str(k): str(v) for k, v in raw_metadata.items() if v is not None}

        content = "\n\n".join(pages).strip()
        if not content:
            raise ValueError("PDF did not contain extractable text")
        metadata["page_count"] = page_count
        metadata["content_chars"] = len(content)
        return content, metadata


def ingest_document(title: str, content: str, source: str | None = None, metadata: dict | None = None) -> list[ChunkRecord]:
    """Stable function entry point for future Spring Boot integration."""
    return IngestionService().ingest(DocumentInput(title=title, content=content, source=source, metadata=metadata or {}))


def ingest_pdf(file_path: str) -> list[ChunkRecord]:
    """Stable function entry point for future Spring Boot integration."""
    return IngestionService().ingest_pdf_file(file_path)
