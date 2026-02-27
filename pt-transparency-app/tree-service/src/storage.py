from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional, Tuple, cast

from elasticsearch import Elasticsearch, helpers
from redis.client import Redis


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def make_redis() -> Redis:
    url = os.environ.get("REDIS_URL", "redis://redis:6379/0")
    return Redis.from_url(url, decode_responses=True)


def make_es() -> Elasticsearch:
    url = os.environ.get("ELASTICSEARCH_URL", "http://elasticsearch:9200")
    return Elasticsearch(url)


def es_index_name() -> str:
    """Indice per doc nodo durante crawl (bulk_index). Non usato da GET /tree/indexed."""
    return os.environ.get("TREE_ES_INDEX", "transparency-tree")


def nav_index_name() -> str:
    """Indice nav docs: fonte unica per GET /tree/indexed (schema=tabella1 e schema=raw)."""
    return os.environ.get("TREE_NAV_INDEX", "transparency-nav")


def ensure_index(es: Elasticsearch) -> None:
    idx = es_index_name()
    if es.indices.exists(index=idx):
        es.indices.put_mapping(
            index=idx,
            properties={
                "path_titles": {"type": "keyword"},
                "path_text": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "meta": {"type": "flattened"},
                "node_kind": {"type": "keyword"},
            },
        )
        return
    es.indices.create(
        index=idx,
        mappings={
            "properties": {
                "job_id": {"type": "keyword"},
                "root_url": {"type": "keyword"},
                "node_id": {"type": "keyword"},
                "parent_id": {"type": "keyword"},
                "type": {"type": "keyword"},
                "node_kind": {"type": "keyword"},
                "url": {"type": "keyword"},
                "canonical_url": {"type": "keyword"},
                "depth": {"type": "integer"},
                "title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "description": {"type": "text"},
                "author": {"type": "keyword"},
                "last_modified": {"type": "date", "ignore_malformed": True},
                "fetched_at": {"type": "date"},
                "path_titles": {"type": "keyword"},
                "path_text": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "meta": {"type": "flattened"},
            }
        },
        settings={"index.refresh_interval": "5s"},
    )


def ensure_nav_index(es: Elasticsearch) -> None:
    idx = nav_index_name()
    if es.indices.exists(index=idx):
        es.indices.put_mapping(
            index=idx,
            properties={
                "job_id": {"type": "keyword"},
                "root_url": {"type": "keyword"},
                "node_id": {"type": "keyword"},
                "parent_id": {"type": "keyword"},
                "node_kind": {"type": "keyword"},
                "url": {"type": "keyword"},
                "depth": {"type": "integer"},
                "title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "fetched_at": {"type": "date"},
                "path_titles": {"type": "keyword"},
                "path_text": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "path_labeled": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "meta": {"type": "flattened"},
            },
        )
        return

    es.indices.create(
        index=idx,
        mappings={
            "properties": {
                "job_id": {"type": "keyword"},
                "root_url": {"type": "keyword"},
                "node_id": {"type": "keyword"},
                "parent_id": {"type": "keyword"},
                "node_kind": {"type": "keyword"},
                "url": {"type": "keyword"},
                "depth": {"type": "integer"},
                "title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "fetched_at": {"type": "date"},
                "path_titles": {"type": "keyword"},
                "path_text": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "path_labeled": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "meta": {"type": "flattened"},
            }
        },
        settings={"index.refresh_interval": "5s"},
    )


def bulk_index(es: Elasticsearch, docs: List[Dict[str, Any]]) -> int:
    if not docs:
        return 0
    ensure_index(es)
    idx = es_index_name()
    actions = []
    for d in docs:
        actions.append({"_op_type": "index", "_index": idx, "_id": d["node_id"], "_source": d})
    helpers.bulk(es, actions, raise_on_error=False, request_timeout=60)
    return len(docs)


def bulk_index_nav(es: Elasticsearch, docs: List[Dict[str, Any]]) -> int:
    if not docs:
        return 0
    ensure_nav_index(es)
    idx = nav_index_name()
    actions = []
    for d in docs:
        actions.append({"_op_type": "index", "_index": idx, "_id": d["node_id"], "_source": d})
    helpers.bulk(es, actions, raise_on_error=False, request_timeout=60)
    es.indices.refresh(index=idx)
    return len(docs)


def delete_by_root_url(es: Elasticsearch, *, index: str, root_url: str) -> None:
    if not es.indices.exists(index=index):
        return
    body = {"query": {"bool": {"filter": [{"term": {"root_url": root_url}}]}}}
    es.delete_by_query(index=index, body=body, conflicts="proceed", refresh=True, wait_for_completion=True, request_timeout=60)


def delete_by_root_url_except_job(es: Elasticsearch, *, index: str, root_url: str, keep_job_id: str) -> None:
    if not es.indices.exists(index=index):
        return
    body = {
        "query": {
            "bool": {
                "filter": [{"term": {"root_url": root_url}}],
                "must_not": [{"term": {"job_id": keep_job_id}}],
            }
        }
    }
    es.delete_by_query(index=index, body=body, conflicts="proceed", refresh=True, wait_for_completion=True, request_timeout=60)


def redis_set_json(r: Redis, key: str, value: Any, ttl_sec: int | None = None) -> None:
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    if ttl_sec:
        r.setex(key, ttl_sec, payload)
    else:
        r.set(key, payload)


def redis_get_json(r: Redis, key: str) -> Any | None:
    raw = cast(Optional[str], r.get(key))
    if not raw:
        return None
    return json.loads(raw)
