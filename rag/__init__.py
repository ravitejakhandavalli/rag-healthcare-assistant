"""Standalone Python RAG engine for Spring Boot or FastAPI integration."""

from rag.generation import GenerationService, generate_answer
from rag.ingestion import IngestionService, ingest_document
from rag.retrieval import RetrievalService, retrieve_context

__all__ = [
    "GenerationService",
    "IngestionService",
    "RetrievalService",
    "generate_answer",
    "ingest_document",
    "retrieve_context",
]
