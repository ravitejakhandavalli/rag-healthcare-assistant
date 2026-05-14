from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    top_k: int = Field(default=6, ge=1, le=20)


class CitationItem(BaseModel):
    index: int
    chunk_id: str
    document_id: str
    source: str | None
    score: float
    confidence: float
    excerpt: str


class AskResponse(BaseModel):
    answer: str
    citations: list[CitationItem]
    cached: bool = False


class IngestResponse(BaseModel):
    message: str
    document_id: str
    chunks: int
