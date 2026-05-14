"""Redis-backed answer cache."""

import hashlib
import json

from rag.config import RagSettings
from rag.logging import log_event


class AnswerCache:
    def __init__(self, settings: RagSettings) -> None:
        self._settings = settings
        self._client = None

    def _redis(self):
        if self._client is None:
            import redis

            self._client = redis.Redis.from_url(self._settings.redis_url, decode_responses=True)
        return self._client

    def key_for(self, question: str) -> str:
        digest = hashlib.sha256(question.strip().lower().encode("utf-8")).hexdigest()
        return f"rag:answer:{digest}"

    def get(self, question: str) -> dict | None:
        key = self.key_for(question)
        try:
            raw = self._redis().get(key)
        except Exception as exc:
            log_event("rag.cache.get_failed", key=key, error=str(exc))
            return None
        return json.loads(raw) if raw else None

    def set(self, question: str, payload: dict) -> None:
        key = self.key_for(question)
        try:
            self._redis().setex(key, self._settings.cache_ttl_seconds, json.dumps(payload, default=str))
        except Exception as exc:
            log_event("rag.cache.set_failed", key=key, error=str(exc))
