# RAG Healthcare Assistant

Dockerized Python RAG API with PDF ingestion, pgvector hybrid retrieval, Redis caching, and GPT-4o-mini generation.

## Structure

```text
rag-healthcare-assistant/
|-- backend/
|   `-- app/
|       |-- main.py
|       |-- schemas.py
|       `-- routers/
|-- rag/
|   |-- ingestion.py
|   |-- retrieval.py
|   |-- generation.py
|   `-- tests/
|-- kubernetes/
|-- docs/
|-- .github/workflows/
|-- Dockerfile
|-- docker-compose.yml
|-- requirements.txt
|-- .env.example
`-- README.md
```

## Run (Docker Only)

1. Create env file:

```bash
cp .env.example .env
```

2. Set `OPENAI_API_KEY` in `.env`.

3. Start all services:

```bash
docker compose up --build
```

API base URL: `http://localhost:8000/api/v1`

## Test APIs

Ingest PDF:

```bash
curl -X POST "http://localhost:8000/api/v1/ingest" \
  -F "file=@/absolute/path/to/file.pdf"
```

Ask question:

```bash
curl -X POST "http://localhost:8000/api/v1/ask" \
  -H "Content-Type: application/json" \
  -d '{"question":"Summarize key findings from uploaded documents","top_k":6}'
```

## API

- `POST /api/v1/ingest`
- `POST /api/v1/rag/ingest`
- `POST /api/v1/ask`
- `POST /api/v1/rag/ask`
- `GET /health`
