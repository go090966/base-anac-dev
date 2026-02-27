from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from typing import Any, Dict, Optional


def _utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _stable_id(text: str) -> str:
    return hashlib.sha1((text or "").encode("utf-8"), usedforsecurity=False).hexdigest()


def documents_index_name() -> str:
    return "pt-documents"


def ensure_documents_index(es: Any) -> None:
    idx = documents_index_name()
    try:
        if es.indices.exists(index=idx):
            return
    except Exception:
        return
    mapping = {
        "settings": {"index": {"number_of_shards": 1, "number_of_replicas": 0}},
        "mappings": {
            "dynamic": True,
            "properties": {
                "url": {"type": "keyword"},
                "root_url": {"type": "keyword"},
                "pa_id": {"type": "keyword"},
                "kind": {"type": "keyword"},
                "content_type": {"type": "keyword"},
                "text": {"type": "text"},
                "summary": {"type": "text"},
                "meta": {"type": "object", "dynamic": True},
                "ai_meta": {"type": "object", "dynamic": True},
                "created_at": {"type": "date"},
            },
        },
    }
    try:
        es.indices.create(index=idx, mappings=mapping.get("mappings"), settings=mapping.get("settings"))
    except Exception:
        return


def index_document(
    es: Any,
    *,
    url: str,
    root_url: str | None,
    pa_id: str | None,
    kind: str,
    content_type: str,
    text: str,
    summary: str,
    meta: Dict[str, Any] | None,
    ai_meta: Dict[str, Any] | None,
) -> Dict[str, Any]:
    ensure_documents_index(es)
    body: Dict[str, Any] = {
        "url": url,
        "root_url": root_url,
        "pa_id": pa_id,
        "kind": kind,
        "content_type": content_type,
        "text": text,
        "summary": summary,
        "meta": meta or {},
        "ai_meta": ai_meta or {},
        "created_at": _utcnow_iso(),
    }
    doc_id = _stable_id(url + "|" + body["created_at"])
    es.index(index=documents_index_name(), id=doc_id, document=body, refresh=False)
    return {"id": doc_id, "document": body}


def get_latest_by_url(es: Any, *, url: str) -> Optional[Dict[str, Any]]:
    ensure_documents_index(es)
    idx = documents_index_name()
    try:
        r = es.search(
            index=idx,
            body={
                "size": 1,
                "sort": [{"created_at": "desc"}],
                "query": {"bool": {"filter": [{"term": {"url": url}}]}},
            },
            request_timeout=10,
        )
    except Exception:
        return None
    hits = (r.get("hits") or {}).get("hits") or []
    if not hits or not isinstance(hits[0], dict):
        return None
    return hits[0].get("_source")


def search_documents(es: Any, *, q: str, size: int) -> Dict[str, Any]:
    ensure_documents_index(es)
    idx = documents_index_name()
    qn = (q or "").strip()
    if not qn:
        body = {"query": {"match_all": {}}, "size": int(size), "sort": [{"created_at": "desc"}]}
    else:
        body = {
            "query": {"multi_match": {"query": qn, "fields": ["summary^2", "text", "url^3"]}},
            "size": int(size),
            "sort": [{"created_at": "desc"}],
        }
    r = es.search(index=idx, body=body, request_timeout=10)
    hits = (r.get("hits") or {}).get("hits") or []
    out = []
    for h in hits:
        if isinstance(h, dict) and isinstance(h.get("_source"), dict):
            out.append(h["_source"])
    total = (r.get("hits") or {}).get("total") or {}
    if isinstance(total, dict):
        total_val = int(total.get("value") or 0)
    else:
        total_val = int(total or 0)
    return {"total": total_val, "items": out}
