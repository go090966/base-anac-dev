from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any, Dict

from elasticsearch import Elasticsearch
from redis import Redis


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def make_es() -> Elasticsearch:
    url = os.environ.get("ELASTICSEARCH_URL", "http://elasticsearch:9200")
    return Elasticsearch(url)


def make_redis() -> Redis:
    url = os.environ.get("REDIS_URL", "redis://redis:6379/0")
    return Redis.from_url(url, decode_responses=True)


def es_index_name() -> str:
    return os.environ.get("TREE_ES_INDEX", "transparency-tree")


def nav_index_name() -> str:
    return os.environ.get("TREE_NAV_INDEX", "transparency-nav")


def _ensure_index(es: Elasticsearch, index: str, mapping: Dict[str, Any]) -> None:
    try:
        if es.indices.exists(index=index):
            return
    except Exception:
        return
    try:
        es.indices.create(index=index, mappings=mapping.get("mappings"), settings=mapping.get("settings"))
    except Exception:
        return


def _tree_mapping() -> Dict[str, Any]:
    return {
        "settings": {"index": {"number_of_shards": 1, "number_of_replicas": 0}},
        "mappings": {
            "dynamic": True,
            "properties": {
                "root_url": {"type": "keyword"},
                "job_id": {"type": "keyword"},
                "node_id": {"type": "keyword"},
                "parent_id": {"type": "keyword"},
                "type": {"type": "keyword"},
                "url": {"type": "keyword"},
                "canonical_url": {"type": "keyword"},
                "depth": {"type": "integer"},
                "title": {"type": "text", "fields": {"keyword": {"type": "keyword", "ignore_above": 512}}},
                "description": {"type": "text"},
                "author": {"type": "keyword"},
                "last_modified": {"type": "keyword"},
                "fetched_at": {"type": "date"},
            },
        },
    }


def _nav_mapping() -> Dict[str, Any]:
    return {
        "settings": {"index": {"number_of_shards": 1, "number_of_replicas": 0}},
        "mappings": {
            "dynamic": True,
            "properties": {
                "root_url": {"type": "keyword"},
                "job_id": {"type": "keyword"},
                "node_id": {"type": "keyword"},
                "parent_id": {"type": "keyword"},
                "node_kind": {"type": "keyword"},
                "type": {"type": "keyword"},
                "title": {"type": "text", "fields": {"keyword": {"type": "keyword", "ignore_above": 512}}},
                "url": {"type": "keyword"},
                "meta": {"type": "object", "dynamic": True},
                "path_text": {"type": "text"},
                "path_labeled": {"type": "text"},
                "depth": {"type": "integer"},
                "fetched_at": {"type": "date"},
            },
        },
    }


def bulk_index(es: Elasticsearch, docs: list[Dict[str, Any]]) -> int:
    if not docs:
        return 0
    idx = es_index_name()
    _ensure_index(es, idx, _tree_mapping())
    ops: list[Dict[str, Any]] = []
    for d in docs:
        node_id = str(d.get("node_id") or "")
        doc_id = node_id if node_id else None
        ops.append({"index": {"_index": idx, "_id": doc_id}})
        ops.append(d)
    resp = es.bulk(operations=ops, refresh=False)
    if not resp.get("errors"):
        return len(docs)
    items = resp.get("items") or []
    ok = 0
    for it in items:
        if not isinstance(it, dict):
            continue
        r = it.get("index") or it.get("create") or it.get("update") or it.get("delete")
        if isinstance(r, dict) and 200 <= int(r.get("status", 0) or 0) < 300:
            ok += 1
    return ok


def bulk_index_nav(es: Elasticsearch, docs: list[Dict[str, Any]]) -> int:
    if not docs:
        return 0
    idx = nav_index_name()
    _ensure_index(es, idx, _nav_mapping())
    ops: list[Dict[str, Any]] = []
    for d in docs:
        node_id = str(d.get("node_id") or "")
        doc_id = node_id if node_id else None
        ops.append({"index": {"_index": idx, "_id": doc_id}})
        ops.append(d)
    resp = es.bulk(operations=ops, refresh=False)
    if not resp.get("errors"):
        return len(docs)
    items = resp.get("items") or []
    ok = 0
    for it in items:
        if not isinstance(it, dict):
            continue
        r = it.get("index") or it.get("create") or it.get("update") or it.get("delete")
        if isinstance(r, dict) and 200 <= int(r.get("status", 0) or 0) < 300:
            ok += 1
    return ok


def delete_by_root_url_except_job(es: Elasticsearch, *, index: str, root_url: str, keep_job_id: str) -> None:
    es.delete_by_query(
        index=index,
        body={
            "query": {
                "bool": {
                    "filter": [{"term": {"root_url": root_url}}],
                    "must_not": [{"term": {"job_id": keep_job_id}}],
                }
            }
        },
        conflicts="proceed",
        refresh=False,
        wait_for_completion=True,
    )


def redis_get_json(redis: Redis, key: str) -> Any:
    raw = redis.get(key)
    if not isinstance(raw, str) or not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None


def redis_set_json(redis: Redis, key: str, value: Any, *, ttl_sec: int) -> None:
    raw = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    if ttl_sec and ttl_sec > 0:
        redis.setex(key, ttl_sec, raw)
    else:
        redis.set(key, raw)
