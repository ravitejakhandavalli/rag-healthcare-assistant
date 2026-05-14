"""PostgreSQL pgvector persistence and hybrid retrieval."""

from collections.abc import Sequence
import json

from rag.config import RagSettings
from rag.schemas import ChunkRecord, RetrievedChunk


class PgVectorStore:
    def __init__(self, settings: RagSettings) -> None:
        self._settings = settings

    def _connect(self, register_pgvector: bool = False):
        import psycopg2

        database_url = self._settings.database_url.replace("postgresql+psycopg2://", "postgresql://")
        conn = psycopg2.connect(database_url)
        if register_pgvector:
            from pgvector.psycopg2 import register_vector

            register_vector(conn)
        return conn

    def ensure_schema(self) -> None:
        statements = [
            "create extension if not exists vector",
            """
            create table if not exists rag_chunks (
                document_id text not null,
                chunk_id text primary key,
                content text not null,
                source text,
                metadata jsonb not null default '{}'::jsonb,
                embedding vector(1536),
                search_vector tsvector generated always as (to_tsvector('english', content)) stored
            )
            """,
            "create index if not exists rag_chunks_search_idx on rag_chunks using gin(search_vector)",
            "create index if not exists rag_chunks_embedding_idx on rag_chunks using ivfflat (embedding vector_cosine_ops)",
        ]
        with self._connect(register_pgvector=False) as conn:
            with conn.cursor() as cursor:
                for statement in statements:
                    cursor.execute(statement)

    def upsert_chunks(self, chunks: Sequence[ChunkRecord], embeddings: Sequence[list[float]]) -> int:
        query = """
            insert into rag_chunks (document_id, chunk_id, content, source, metadata, embedding)
            values (%s, %s, %s, %s, %s::jsonb, %s)
            on conflict (chunk_id) do update set
                content = excluded.content,
                source = excluded.source,
                metadata = excluded.metadata,
                embedding = excluded.embedding
        """
        rows = [
            (
                chunk.document_id,
                chunk.chunk_id,
                chunk.text,
                chunk.metadata.get("source"),
                json.dumps(chunk.metadata),
                embeddings[index],
            )
            for index, chunk in enumerate(chunks)
        ]
        with self._connect(register_pgvector=True) as conn:
            with conn.cursor() as cursor:
                cursor.executemany(query, rows)
        return len(rows)

    def hybrid_search(self, question: str, embedding: list[float], limit: int) -> list[RetrievedChunk]:
        query = """
            with vector_matches as (
                select document_id, chunk_id, content, source, metadata,
                       1 - (embedding <=> %s::vector) as vector_score
                from rag_chunks
                where embedding is not null
                order by embedding <=> %s::vector
                limit %s
            ),
            keyword_matches as (
                select document_id, chunk_id, content, source, metadata,
                       ts_rank_cd(search_vector, plainto_tsquery('english', %s)) as keyword_score
                from rag_chunks
                where search_vector @@ plainto_tsquery('english', %s)
                order by keyword_score desc
                limit %s
            ),
            combined as (
                select document_id, chunk_id, content, source, metadata, vector_score, 0::real as keyword_score
                from vector_matches
                union all
                select document_id, chunk_id, content, source, metadata, 0::real as vector_score, keyword_score
                from keyword_matches
            )
            select document_id, chunk_id, content, source, metadata,
                   max(vector_score) as semantic_score,
                   max(keyword_score) as keyword_score,
                   max(vector_score) * 0.7 + max(keyword_score) * 0.3 as fused_score
            from combined
            group by document_id, chunk_id, content, source, metadata
            order by fused_score desc
            limit %s
        """
        with self._connect(register_pgvector=True) as conn:
            with conn.cursor() as cursor:
                cursor.execute(query, (embedding, embedding, limit, question, question, limit, limit))
                rows = cursor.fetchall()

        max_fused = max((float(row[7] or 0.0) for row in rows), default=0.0)
        return [
            RetrievedChunk(
                document_id=row[0],
                chunk_id=row[1],
                text=row[2],
                source=row[3],
                metadata=row[4] or {},
                semantic_score=float(row[5] or 0.0),
                keyword_score=float(row[6] or 0.0),
                score=float(row[7] or 0.0),
                confidence=(float(row[7] or 0.0) / max_fused) if max_fused > 0 else 0.0,
            )
            for row in rows
        ]
