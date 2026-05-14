from fastapi import FastAPI

from backend.app.routers.rag import router as rag_router


app = FastAPI(title="rag-healthcare-assistant-api", version="1.0.0")
app.include_router(rag_router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
