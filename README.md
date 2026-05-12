# Healthcare RAG Platform Backend

Spring Boot 3 backend scaffolded for Java 21 with JWT authentication, RBAC, PostgreSQL, Redis caching, audit logging, actuator health endpoints, and versioned REST APIs.

## Run

```bash
gradle bootRun
```

Or run the full stack:

```bash
docker compose up --build
```

Required services:

- PostgreSQL on `localhost:5432`, database `healthcare_rag`
- Redis on `localhost:6379`

Override settings with environment variables such as `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `REDIS_HOST`, `JWT_SECRET`, and `JWT_ISSUER`.

## API

- `POST /api/v1/auth/login`
- `POST /api/v1/knowledge/ask`
- `POST /api/v1/knowledge/ingest`
- `GET /api/v1/knowledge/history`
- `GET /api/v1/health`
- `POST /api/v1/admin/reindex`
- `GET /actuator/health`
- Swagger UI: `/swagger-ui.html`

Seed users:

- `admin@example.com` / `admin123` with `ADMIN`
- `clinician@example.com` / `clinician123` with `CLINICIAN`
