"""Retry handling for network and database calls."""

from collections.abc import Callable
import time
from typing import TypeVar

from rag.logging import log_event

T = TypeVar("T")


def retry(operation: str, attempts: int, backoff_seconds: float, func: Callable[[], T]) -> T:
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            return func()
        except Exception as exc:
            last_error = exc
            log_event("rag.retry", operation=operation, attempt=attempt, error=str(exc))
            if attempt < attempts:
                time.sleep(backoff_seconds * attempt)

    if last_error is None:
        raise RuntimeError(f"{operation} failed without an exception")
    raise last_error
