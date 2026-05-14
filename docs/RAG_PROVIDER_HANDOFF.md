# RAG Provider Handoff

## Current blocker

The current failure is not an application bug.

OpenAI is returning:

- `429 Too Many Requests`
- `type=insufficient_quota`

That means:

1. The API key is being read correctly.
2. The network path to OpenAI works.
3. Your OpenAI account currently does not have usable API quota for embeddings.

Because embeddings fail first, PDF ingestion cannot complete.

## What is already working

- Docker stack starts successfully.
- API is reachable on `http://localhost:8000`.
- Health endpoint works: `GET /health`
- PostgreSQL with `pgvector` is up.
- Redis is up.
- `/api/v1/ingest` and `/api/v1/ask` are wired correctly.

## Current request flow

### Ingestion

1. `POST /api/v1/ingest`
2. PDF is parsed with `pdfplumber`
3. Text is chunked to `500` tokens with `100` overlap
4. Metadata is extracted
5. Batch embeddings are generated
6. Chunks are stored in PostgreSQL `pgvector`

Main files:

- [rag/ingestion.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/ingestion.py)
- [rag/embeddings.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/embeddings.py)
- [rag/vector_store.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/vector_store.py)

### Retrieval

1. Query embedding is generated
2. Semantic search runs via pgvector cosine similarity
3. Keyword search runs via PostgreSQL full text ranking
4. Scores are fused
5. Top-k chunks are returned with confidence

Main files:

- [rag/retrieval.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/retrieval.py)
- [rag/vector_store.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/vector_store.py)

### Generation

1. Retrieved chunks are formatted as grounded context
2. Few-shot prompt is applied
3. GPT-4o-mini is called through a provider abstraction
4. Citation-aware answer is returned

Main files:

- [rag/generation.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/generation.py)

### API layer

- [backend/app/routers/rag.py](/Users/ravitejakhandavalli/healthcare-rag-platform/backend/app/routers/rag.py)

Endpoints:

- `POST /api/v1/ingest`
- `POST /api/v1/rag/ingest`
- `POST /api/v1/ask`
- `POST /api/v1/rag/ask`

## How to test once you have a funded provider

### Start stack

```bash
docker compose up --build
```

### Verify health

```bash
curl http://localhost:8000/health
```

Expected:

```json
{"status":"ok"}
```

### Ingest a PDF

```bash
curl -X POST "http://localhost:8000/api/v1/ingest" \
  -F "file=@/absolute/path/to/file.pdf"
```

Expected shape:

```json
{
  "message": "Document ingested successfully",
  "document_id": "...",
  "chunks": 12
}
```

### Ask a question

```bash
curl -X POST "http://localhost:8000/api/v1/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"Summarize key findings","top_k":6}'
```

Expected shape:

```json
{
  "answer": "...[1]...[2]...",
  "citations": [
    {
      "index": 1,
      "chunk_id": "...",
      "document_id": "...",
      "source": "...",
      "score": 0.91,
      "confidence": 1.0,
      "excerpt": "..."
    }
  ],
  "cached": false
}
```

## If you want to use a different LLM provider

Important point:

- `Codex` is not a drop-in replacement for both embeddings and answer generation in this pipeline.
- You need two capabilities:
  1. an embedding model
  2. a chat/completion model

### Swap points in code

#### Embeddings provider

Current implementation:

- [rag/embeddings.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/embeddings.py)

Current class:

- `OpenAIEmbeddingProvider`

If you switch providers, replace this class with another adapter that exposes:

- `embed_documents(texts: list[str]) -> list[list[float]]`
- `embed_query(text: str) -> list[float]`

#### LLM provider

Current abstraction:

- [rag/generation.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/generation.py)

Current interface:

- `LLMProvider.generate(prompt: str) -> str`

Current implementation:

- `OpenAILLMProvider`

If you switch providers, add another class implementing `LLMProvider` and pass it into `GenerationService`.

## Practical paths forward

### Option 1: Keep OpenAI

Use a funded OpenAI API key with available quota.

This is the lowest-friction path because the code is already wired for it.

### Option 2: Switch to another hosted provider

Examples:

- Azure OpenAI
- Anthropic for generation plus another embeddings provider
- OpenRouter for generation plus separate embeddings provider

This requires code changes in:

- [rag/embeddings.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/embeddings.py)
- [rag/generation.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/generation.py)

### Option 3: Use local models for development/testing

This is the best path if you do not want API usage costs while developing.

Recommended pattern:

1. local embedding model for ingestion/retrieval
2. local or cheaper hosted chat model for answer generation

This still requires adding provider adapters, but avoids the OpenAI quota blocker.

## What to tell another coding model

If you hand this repo to another model, give it this exact context:

1. The Docker stack is already working on port `8000`.
2. The remaining blocker is external provider quota, not API routing.
3. Ingestion, retrieval, and generation are already wired.
4. Provider swap points are:
   - [rag/embeddings.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/embeddings.py)
   - [rag/generation.py](/Users/ravitejakhandavalli/healthcare-rag-platform/rag/generation.py)
5. The next task is to add a second provider adapter without changing the API contract.

## Recommendation

If you want to keep moving immediately without OpenAI spend, the most practical next engineering step is:

1. add a non-OpenAI embedding provider
2. add a non-OpenAI `LLMProvider`
3. keep the existing `/ingest` and `/ask` APIs unchanged

That preserves all current integration work and only swaps the provider layer.
