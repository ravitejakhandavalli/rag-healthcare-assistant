"""Typed contracts for Spring Boot and Python callers."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class DocumentInput:
    title: str
    content: str
    source: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ChunkRecord:
    document_id: str
    chunk_id: str
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RetrievedChunk:
    document_id: str
    chunk_id: str
    text: str
    score: float
    source: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    semantic_score: float = 0.0
    keyword_score: float = 0.0
    confidence: float = 0.0


@dataclass(frozen=True)
class GenerationResult:
    answer: str
    sources: list[RetrievedChunk]
    cached: bool = False
