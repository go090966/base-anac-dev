"""Cache Redis per news-crawler-ms."""
from __future__ import annotations

import json
import os
from typing import Any, List, Optional

import redis as redis_lib
from loguru import logger

_REDIS_URL = os.environ.get("REDIS_URL", "redis://redis-dev:6379/3")
_TTL = 1800  # 30 minuti


def _get_client() -> redis_lib.Redis:
    return redis_lib.from_url(_REDIS_URL, decode_responses=True)


def _cache_key(pa_name: str, source: str) -> str:
    safe = pa_name.lower().replace(" ", "_")[:40]
    return f"news_crawler:{safe}:{source}"


def get_cached(pa_name: str, source: str) -> Optional[List[Any]]:
    try:
        r = _get_client()
        raw = r.get(_cache_key(pa_name, source))
        return json.loads(raw) if raw else None
    except Exception as e:
        logger.warning(f"Redis get error: {e}")
        return None


def set_cached(pa_name: str, source: str, articles: List[Any]) -> None:
    try:
        r = _get_client()
        r.setex(_cache_key(pa_name, source), _TTL, json.dumps(articles, ensure_ascii=False))
    except Exception as e:
        logger.warning(f"Redis set error: {e}")
