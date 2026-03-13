"""
Cache Redis per ner-service-ms.
Usa DB 4 (DB 3 è riservato a news-crawler-ms).
TTL default: 60 minuti (analisi NER sono deterministiche).
"""

from __future__ import annotations

import json
import os
from typing import Any

import redis
from loguru import logger

REDIS_URL = os.getenv("REDIS_URL", "redis://redis-dev:6379/4")
_TTL = 3600  # 1 ora

_pool: redis.ConnectionPool | None = None


def _get_client() -> redis.Redis:
    global _pool
    if _pool is None:
        _pool = redis.ConnectionPool.from_url(REDIS_URL, decode_responses=True)
    return redis.Redis(connection_pool=_pool)


def cache_get(key: str) -> Any | None:
    try:
        client = _get_client()
        raw = client.get(key)
        if raw:
            return json.loads(raw)
    except Exception as exc:
        logger.warning(f"Redis GET fallito ({key}): {exc}")
    return None


def cache_set(key: str, value: Any, ttl: int = _TTL) -> None:
    try:
        client = _get_client()
        client.setex(key, ttl, json.dumps(value, ensure_ascii=False))
    except Exception as exc:
        logger.warning(f"Redis SET fallito ({key}): {exc}")


def make_cache_key(pa_name: str, text_hash: str) -> str:
    return f"ner:{pa_name.lower().replace(' ', '_')}:{text_hash}"
