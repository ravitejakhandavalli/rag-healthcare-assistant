from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.app.schemas import AskRequest, AskResponse, CitationItem, IngestResponse
from rag.generation import GenerationService
from rag.ingestion import IngestionService
from rag.logging import configure_logging, log_event

router = APIRouter(tags=["rag"])

configure_logging()


@router.post("/ingest", response_model=IngestResponse)
@router.post("/rag/ingest", response_model=IngestResponse)
async def ingest_document(file: UploadFile = File(...)) -> IngestResponse:
    filename = file.filename or "uploaded.pdf"
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    payload = await file.read()
    if not payload:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    service = IngestionService()
    try:
        chunks = service.ingest_pdf_bytes(payload, filename)
    except Exception as exc:
        log_event("api.ingest.failed", filename=filename, error=str(exc))
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {exc}") from exc

    if not chunks:
        raise HTTPException(status_code=500, detail="No chunks were produced from PDF")

    log_event("api.ingest.completed", filename=filename, chunks=len(chunks), document_id=chunks[0].document_id)
    return IngestResponse(
        message="Document ingested successfully",
        document_id=chunks[0].document_id,
        chunks=len(chunks),
    )


@router.post("/ask", response_model=AskResponse)
@router.post("/rag/ask", response_model=AskResponse)
def ask_question(payload: AskRequest) -> AskResponse:
    service = GenerationService()
    try:
        result = service.generate(payload.question, top_k=payload.top_k)
    except Exception as exc:
        log_event("api.ask.failed", error=str(exc), question_length=len(payload.question))
        raise HTTPException(status_code=500, detail=f"Question answering failed: {exc}") from exc

    citations: list[CitationItem] = []
    for index, source in enumerate(result.sources, start=1):
        citations.append(
            CitationItem(
                index=index,
                chunk_id=source.chunk_id,
                document_id=source.document_id,
                source=source.source,
                score=source.score,
                confidence=source.confidence,
                excerpt=source.text[:300],
            )
        )

    return AskResponse(
        answer=result.answer,
        citations=citations,
        cached=result.cached,
    )
