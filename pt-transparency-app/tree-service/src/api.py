from __future__ import annotations

import asyncio
import os
import time
import uuid
from datetime import datetime, timezone
import logging
from typing import Any, Dict, Optional
from typing import cast
import json

from fastapi import Depends, FastAPI, HTTPException, Response
import httpx
from redis.client import Redis

from .classifier import classify, get_l1_order, TABELLA1

from .auth import issue_token, require_auth
from .crawl4ai_client import make_crawl4ai_client
from .crawler import crawl_tree
from .models import CrawlTreeRequest, CrawlTreeResponse, CrawlStats, LoginRequest, TokenResponse
from .storage import make_es, make_redis, nav_index_name, redis_get_json, redis_set_json
from .utils import is_ignored_title, normalize_url, stable_id


app = FastAPI(title="Transparency Tree Service", version="0.1.0")
logger = logging.getLogger("tree-service")


def es_debug_enabled() -> bool:
    v = (os.environ.get("TREE_DEBUG_ES", "") or "").strip().lower()
    return v in {"1", "true", "yes", "on"}


def indexed_cache_enabled() -> bool:
    v = (os.environ.get("TREE_INDEXED_CACHE_ENABLED", "") or "").strip().lower()
    if v == "":
        return False
    return v in {"1", "true", "yes", "on"}


def nav_job_key(root_norm: str) -> str:
    return f"nav:last_job:{stable_id(root_norm)}"


def nav_refresh_error_key(root_norm: str) -> str:
    return f"nav:last_error:{stable_id(root_norm)}"


def nav_refresh_warning_key(root_norm: str) -> str:
    return f"nav:last_warning:{stable_id(root_norm)}"


def nav_refresh_ok_key(root_norm: str) -> str:
    return f"nav:last_refresh_ok:{stable_id(root_norm)}"


def nav_refresh_inflight_key(root_norm: str) -> str:
    return f"nav:refresh_inflight:{stable_id(root_norm)}"


def navtree_cache_key(root_norm: str) -> str:
    return f"navtree:{stable_id(root_norm)}"


def navtree_meta_key(root_norm: str) -> str:
    return f"navtree_meta:{stable_id(root_norm)}"


def _nav_es_query(*, root_url: str, job_id: str | None, search_after: list[Any] | None) -> dict[str, Any]:
    filters: list[dict[str, Any]] = [{"term": {"root_url": root_url}}]
    if job_id:
        filters.append({"term": {"job_id": job_id}})
    body: dict[str, Any] = {
        "size": 10000,
        "sort": [{"node_id": "asc"}],
        "query": {"bool": {"filter": filters}},
        "_source": ["node_id", "parent_id", "node_kind", "title", "url", "meta", "path_text", "path_labeled", "depth"],
    }
    if search_after:
        body["search_after"] = search_after
    return body


def _nav_es_count_query(*, root_url: str, job_id: str | None) -> dict[str, Any]:
    filters: list[dict[str, Any]] = [{"term": {"root_url": root_url}}]
    if job_id:
        filters.append({"term": {"job_id": job_id}})
    return {"query": {"bool": {"filter": filters}}}


def _detect_nav_job_id(es: Any, *, root_url: str) -> str | None:
    try:
        idx = nav_index_name()
        body = {
            "size": 0,
            "query": {"bool": {"filter": [{"term": {"root_url": root_url}}]}},
            "aggs": {"jobs": {"terms": {"field": "job_id", "size": 1, "order": {"_count": "desc"}}}},
        }
        r = es.search(index=idx, body=body, request_timeout=10)
        buckets = (((r.get("aggregations") or {}).get("jobs") or {}).get("buckets")) or []
        if buckets and isinstance(buckets[0], dict):
            k = buckets[0].get("key")
            if isinstance(k, str) and k.strip():
                return k.strip()
    except Exception:
        return None
    return None


def _cached_tree_is_stale(*, last_job_id: str | None, cached_job_id: str | None) -> bool:
    if last_job_id and not cached_job_id:
        return True
    if cached_job_id and not last_job_id:
        return False
    if not last_job_id or not cached_job_id:
        return False
    return last_job_id != cached_job_id


def get_redis() -> Redis:
    return make_redis()


def get_es() -> Any:
    return make_es()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/auth/login", response_model=TokenResponse)
def login(req: LoginRequest):
    user = os.environ.get("TREE_USER", "admin")
    pwd = os.environ.get("TREE_PASSWORD", "admin")
    if req.username != user or req.password != pwd:
        raise HTTPException(status_code=401, detail="invalid_credentials")
    return TokenResponse(access_token=issue_token(req.username))


@app.post("/crawl", response_model=CrawlTreeResponse)
async def crawl(
    req: CrawlTreeRequest,
    _user: Dict[str, Any] = Depends(require_auth),
    redis: Redis = Depends(get_redis),
    es: Any = Depends(get_es),
):
    job_id = uuid.uuid4().hex
    started = datetime.now(timezone.utc)
    norm = normalize_url(str(req.url)) or str(req.url)
    inflight_key = nav_refresh_inflight_key(norm)
    ok_key = nav_refresh_ok_key(norm)
    err_key = nav_refresh_error_key(norm)
    warn_key = nav_refresh_warning_key(norm)
    try:
        redis.set(inflight_key, job_id, ex=60 * 60)
    except Exception:
        pass
    c4a = make_crawl4ai_client()
    try:
        result = await crawl_tree(
            job_id=job_id,
            root_url=str(req.url),
            max_pages=req.max_pages,
            depth_limit=req.depth_limit,
            throttle_ms=req.throttle_ms,
            resume=req.resume,
            index=req.index,
            redis=redis,
            es=es,
            c4a=c4a,
        )
    finally:
        try:
            if cast(Optional[str], redis.get(inflight_key)) == job_id:
                redis.delete(inflight_key)
        except Exception:
            pass
    if result.visited_pages == 0:
        try:
            redis.set(err_key, "root_fetch_failed", ex=60 * 60)
        except Exception:
            pass
        raise HTTPException(status_code=502, detail="root_fetch_failed")

    if req.index and es is not None and result.docs_indexed > 0:
        try:
            redis.set(nav_job_key(norm), job_id)
        except Exception:
            pass
        try:
            redis.set(ok_key, datetime.now(timezone.utc).isoformat())
            redis.delete(err_key)
            redis.delete(warn_key)
        except Exception:
            pass
        try:
            redis.delete(navtree_cache_key(norm))
            redis.delete(navtree_meta_key(norm))
        except Exception:
            pass
    discovered = int(cast(Any, redis.hlen(f"job:{job_id}:nodes")) or 0)
    stats = CrawlStats(
        job_id=job_id,
        root_url=str(req.url),
        started_at=started,
        finished_at=datetime.now(timezone.utc),
        visited_pages=result.visited_pages,
        discovered_nodes=discovered,
        indexed_nodes=result.docs_indexed,
        failed_nodes=result.failed,
        status="done",
    )
    return CrawlTreeResponse(job_id=job_id, status="done", stats=stats)


@app.get("/tree")
def tree(url: str | None = None, redis: Redis = Depends(get_redis)):
    if url:
        norm = normalize_url(url) or url
        key = f"tree:{stable_id(norm)}"
        payload = redis_get_json(redis, key)
        if payload is None:
            raise HTTPException(status_code=404, detail="tree_not_found")
        return payload
    job = redis.get("tree:last_job")
    if not job:
        raise HTTPException(status_code=404, detail="tree_not_found")
    nodes_key = f"job:{job}:nodes"
    root_url = None
    raw_nodes = cast(dict[str, str], redis.hgetall(nodes_key) or {})
    for _id, raw in raw_nodes.items():
        if _id and raw:
            try:
                import json

                d = json.loads(raw)
                if d.get("depth") == 0 and d.get("url"):
                    root_url = d.get("url")
                    break
            except Exception:
                continue
    if not root_url:
        raise HTTPException(status_code=404, detail="tree_not_found")
    key = f"tree:{stable_id(root_url)}"
    payload = redis_get_json(redis, key)
    if payload is None:
        raise HTTPException(status_code=404, detail="tree_not_found")
    return payload


def _fetch_all_nav_docs(es: Any, *, root_url: str, job_id: str | None) -> list[dict[str, Any]]:
    """Fetch nav docs da transparency-nav. Fonte unica per ricostruzione albero (raw e tabella1)."""
    idx = nav_index_name()
    out: list[dict[str, Any]] = []
    search_after: list[Any] | None = None
    started_at = time.perf_counter()
    while True:
        body = _nav_es_query(root_url=root_url, job_id=job_id, search_after=search_after)
        r = es.search(index=idx, body=body, request_timeout=30)
        hits = (r.get("hits") or {}).get("hits") or []
        if not hits:
            break
        for h in hits:
            src = h.get("_source") or {}
            if isinstance(src, dict) and src.get("node_id"):
                out.append(src)
        last = hits[-1].get("sort")
        if not last:
            break
        search_after = last
        if len(hits) < 10000:
            break
    if es_debug_enabled():
        elapsed_ms = int((time.perf_counter() - started_at) * 1000)
        logger.info("es.nav.fetch_all root_url=%s job_id=%s docs=%d elapsed_ms=%d", root_url, job_id or "-", len(out), elapsed_ms)
    return out


def _build_tree_from_nav_docs(docs: list[dict[str, Any]]) -> dict[str, Any]:
    nodes: dict[str, dict[str, Any]] = {}
    children_by_parent: dict[str, list[str]] = {}
    root_id: str | None = None
    root_candidates: list[str] = []

    for d in docs:
        node_id = str(d.get("node_id") or "").strip()
        if not node_id:
            continue
        parent_id = d.get("parent_id")
        if isinstance(parent_id, str) and parent_id.strip():
            children_by_parent.setdefault(parent_id, []).append(node_id)
        else:
            root_candidates.append(node_id)
        nodes[node_id] = d

    def is_category(node_id: str) -> bool:
        n = nodes.get(node_id) or {}
        return str(n.get("node_kind") or "") == "category"

    def title_of(node_id: str) -> str:
        n = nodes.get(node_id) or {}
        return str(n.get("title") or "").strip()

    def depth_of(node_id: str) -> int | None:
        n = nodes.get(node_id) or {}
        d = n.get("depth")
        try:
            return int(d)
        except Exception:
            return None

    preferred_title = "Amministrazione Trasparente"
    for cid in root_candidates:
        if is_category(cid) and title_of(cid) == preferred_title:
            root_id = cid
            break

    if root_id is None:
        cats = [cid for cid in root_candidates if is_category(cid)]
        if cats:
            by_depth0 = [cid for cid in cats if depth_of(cid) == 0]
            root_id = (by_depth0 or cats)[0]

    if root_id is None and root_candidates:
        root_id = max(root_candidates, key=lambda cid: len(children_by_parent.get(cid, [])))

    def make_node(node_id: str) -> dict[str, Any]:
        d = nodes.get(node_id) or {}
        kind = str(d.get("node_kind") or "category")
        path_text = d.get("path_text")
        path_labeled = d.get("path_labeled")
        out: dict[str, Any] = {
            "title": str(d.get("title") or "").strip(),
            "url": d.get("url"),
            "type": "file" if kind == "file" else "page",
        }
        meta = d.get("meta")
        if isinstance(meta, dict) and meta:
            out["meta"] = meta
        if kind == "file":
            if isinstance(out.get("meta"), dict):
                if isinstance(path_text, str) and path_text.strip():
                    out["meta"].setdefault("path_text", path_text)
                if isinstance(path_labeled, str) and path_labeled.strip():
                    out["meta"].setdefault("path_labeled", path_labeled)
        child_ids = sorted(children_by_parent.get(node_id, []), key=lambda cid: str((nodes.get(cid) or {}).get("title") or ""))
        if child_ids:
            out["children"] = [make_node(cid) for cid in child_ids]
        return out

    if root_id is None:
        return {"title": "Amministrazione Trasparente", "type": "page", "children": []}
    return make_node(root_id)


def _build_tree_tabella1(docs: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Build hierarchical AT tree reorganized according to Tabella 1 (d.lgs. 33/2013).

    1. Build the raw tree first.
    2. Classify each direct child of root into L1 (and optionally L2) sections.
    3. Group them under virtual L1 section nodes preserving their subtrees.
    """
    raw_tree = _build_tree_from_nav_docs(docs)
    raw_children = raw_tree.get("children") or []
    if not raw_children:
        return raw_tree

    # Classify each top-level child
    classified: dict[str, list[dict]] = {}          # at_code_l1 -> list of (classification, child)
    unclassified: list[dict] = []

    for child in raw_children:
        title = child.get("title", "")
        url = child.get("url", "")
        path_text = ""
        if isinstance(child.get("meta"), dict):
            path_text = child["meta"].get("path_text", "")
        result = classify(title, url, path_text)
        code_l1 = result.get("at_code_l1")
        if code_l1:
            classified.setdefault(code_l1, []).append({"classification": result, "node": child})
        else:
            unclassified.append(child)

    # Build section nodes
    l1_order = get_l1_order()
    section_nodes: list[dict] = []

    for code, label in l1_order:
        items = classified.get(code, [])
        if not items:
            continue  # Skip empty sections

        sec_def = TABELLA1.get(code, {})
        subsections = sec_def.get("subsections", {})

        if subsections:
            # Group items into L2 subsections
            l2_groups: dict[str, list[dict]] = {}
            l1_only: list[dict] = []

            for item in items:
                cl = item["classification"]
                code_l2 = cl.get("at_code_l2")
                if code_l2:
                    l2_groups.setdefault(code_l2, []).append(item["node"])
                else:
                    l1_only.append(item["node"])

            section_children: list[dict] = []

            # Add L2 subsection nodes
            sub_codes = sorted(subsections.keys(), key=lambda c: tuple(int(x) for x in c.split(".")))
            for sub_code in sub_codes:
                sub_items = l2_groups.get(sub_code, [])
                if not sub_items:
                    continue
                sub_label = subsections[sub_code]["label"]
                if len(sub_items) == 1:
                    # Single item: use the item directly but update title to show section context
                    node = sub_items[0]
                    section_children.append(node)
                else:
                    # Multiple items: create a subsection folder
                    sub_node = {
                        "title": sub_label,
                        "type": "page",
                        "at_section": sub_code,
                        "children": sub_items,
                    }
                    section_children.append(sub_node)

            # Add L1-only items (no L2 match)
            section_children.extend(l1_only)

            section_node = {
                "title": f"{code}. {label}",
                "type": "page",
                "at_section": code,
                "children": section_children,
            }
        else:
            # No subsections — children go directly under L1
            child_nodes = [item["node"] for item in items]
            section_node = {
                "title": f"{code}. {label}",
                "type": "page",
                "at_section": code,
                "children": child_nodes,
            }

        section_nodes.append(section_node)

    # Unclassified items
    if unclassified:
        section_nodes.append({
            "title": "Non classificato",
            "type": "page",
            "at_section": "0",
            "children": unclassified,
        })

    return {
        "title": raw_tree.get("title", "Amministrazione Trasparente"),
        "url": raw_tree.get("url"),
        "type": "page",
        "children": section_nodes,
    }


@app.get("/tree/indexed")
def tree_indexed(url: str | None = None, fresh: bool = False, response: Response = None, redis: Redis = Depends(get_redis), es: Any = Depends(get_es)):
    """Albero da transparency-nav. schema=tabella1 (default): riorganizzato d.lgs. 33/2013; schema=raw: struttura grezza."""
    if not url or not str(url).strip():
        job = redis.get("tree:last_job")
        if not job:
            raise HTTPException(status_code=404, detail="nav_not_indexed")
        nodes_key = f"job:{job}:nodes"
        root_url = None
        raw_nodes = cast(dict[str, str], redis.hgetall(nodes_key) or {})
        for _id, raw in raw_nodes.items():
            if _id and raw:
                try:
                    import json

                    d = json.loads(raw)
                    if d.get("depth") == 0 and d.get("url"):
                        root_url = d.get("url")
                        break
                except Exception:
                    continue
        if not root_url:
            raise HTTPException(status_code=404, detail="nav_not_indexed")
        url = str(root_url)

    norm = normalize_url(str(url)) or str(url)
    if es is None:
        raise HTTPException(status_code=503, detail="es_disabled")
    cache_ttl = int(os.environ.get("TREE_ES_TREE_TTL_SEC", "300"))
    cache_key = navtree_cache_key(norm)
    meta_key = navtree_meta_key(norm)
    last_job_id = cast(Optional[str], redis.get(nav_job_key(norm)))
    if not last_job_id:
        detected = _detect_nav_job_id(es, root_url=norm)
        if detected:
            last_job_id = detected
            try:
                if indexed_cache_enabled():
                    redis.set(nav_job_key(norm), detected)
            except Exception:
                pass
    cached_job_id: str | None = None
    cache_status = "miss"

    cache_on = indexed_cache_enabled()
    if not fresh and cache_on:
        cached = redis_get_json(redis, cache_key)
        meta = redis_get_json(redis, meta_key)
        if isinstance(meta, dict) and isinstance(meta.get("job_id"), str):
            cached_job_id = cast(str, meta.get("job_id"))
        if isinstance(cached, dict) and not _cached_tree_is_stale(last_job_id=last_job_id, cached_job_id=cached_job_id):
            cache_status = "hit"
            if response is not None:
                try:
                    response.headers["X-Tree-Cache"] = "hit"
                    ttl = redis.ttl(cache_key)
                    if ttl is not None:
                        response.headers["X-Tree-Cache-TTL"] = str(ttl)
                    if cached_job_id:
                        response.headers["X-Tree-Nav-Job"] = cached_job_id
                except Exception:
                    pass
            if es_debug_enabled():
                logger.info("tree.indexed cache_hit root_url=%s ttl_sec=%d job_id=%s", norm, cache_ttl, cached_job_id or "-")
            return cached
        if isinstance(cached, dict) and _cached_tree_is_stale(last_job_id=last_job_id, cached_job_id=cached_job_id):
            cache_status = "stale"

    if es_debug_enabled():
        logger.info("tree.indexed cache_%s root_url=%s fresh=%s job_id=%s", cache_status, norm, fresh, last_job_id or "-")
    try:
        docs = _fetch_all_nav_docs(es, root_url=norm, job_id=last_job_id)
    except Exception:
        docs = []
    if not docs:
        if es_debug_enabled():
            logger.info("tree.indexed nav_not_indexed root_url=%s job_id=%s", norm, last_job_id or "-")
        if response is not None:
            try:
                response.headers["X-Tree-Cache"] = "bypass"
            except Exception:
                pass
        raise HTTPException(status_code=404, detail="nav_not_indexed")
    tree_obj = _build_tree_tabella1(docs)
    if cache_on and not fresh:
        redis_set_json(redis, cache_key, tree_obj, ttl_sec=cache_ttl)
        redis_set_json(
            redis,
            meta_key,
            {"job_id": last_job_id, "generated_at": datetime.now(timezone.utc).isoformat(), "docs": len(docs)},
            ttl_sec=cache_ttl,
        )
    if response is not None:
        try:
            response.headers["X-Tree-Cache"] = "disabled" if not cache_on else ("bypass" if fresh else "miss")
            if cache_on:
                ttl = redis.ttl(cache_key)
                if ttl is not None:
                    response.headers["X-Tree-Cache-TTL"] = str(ttl)
            if last_job_id:
                response.headers["X-Tree-Nav-Job"] = last_job_id
        except Exception:
            pass
    return tree_obj


@app.get("/tree/indexed/diagnostics")
def tree_indexed_diagnostics(url: str, redis: Redis = Depends(get_redis), es: Any = Depends(get_es)):
    norm = normalize_url(str(url)) or str(url)
    es_enabled = es is not None
    cache_key = navtree_cache_key(norm)
    meta_key = navtree_meta_key(norm)
    last_job_id = cast(Optional[str], redis.get(nav_job_key(norm)))
    if es_enabled and not last_job_id:
        detected = _detect_nav_job_id(es, root_url=norm)
        if detected:
            last_job_id = detected
            try:
                if indexed_cache_enabled():
                    redis.set(nav_job_key(norm), detected)
            except Exception:
                pass
    inflight = cast(Optional[str], redis.get(nav_refresh_inflight_key(norm)))
    last_ok = cast(Optional[str], redis.get(nav_refresh_ok_key(norm)))
    last_err = cast(Optional[str], redis.get(nav_refresh_error_key(norm)))
    last_warn = cast(Optional[str], redis.get(nav_refresh_warning_key(norm)))

    cached_meta = redis_get_json(redis, meta_key)
    cached_job_id = cached_meta.get("job_id") if isinstance(cached_meta, dict) else None
    cache_ttl = redis.ttl(cache_key)
    meta_ttl = redis.ttl(meta_key)

    es_count = None
    es_error = None
    if not es_enabled:
        es_error = "disabled"
    else:
        try:
            idx = nav_index_name()
            body = _nav_es_count_query(root_url=norm, job_id=last_job_id)
            r = es.count(index=idx, body=body, request_timeout=10)
            es_count = int(r.get("count") or 0)
        except Exception as e:
            es_error = str(e)

    return {
        "root_url": norm,
        "cache": {
            "tree_key": cache_key,
            "meta_key": meta_key,
            "ttl_sec": cache_ttl,
            "meta_ttl_sec": meta_ttl,
            "cached_job_id": cached_job_id,
            "is_stale": _cached_tree_is_stale(
                last_job_id=last_job_id,
                cached_job_id=cached_job_id if isinstance(cached_job_id, str) else None,
            ),
            "meta": cached_meta if isinstance(cached_meta, dict) else None,
        },
        "nav": {
            "last_job_id": last_job_id,
            "refresh_inflight_job_id": inflight,
            "last_refresh_ok_at": last_ok,
            "last_refresh_error": last_err,
            "last_refresh_warning": last_warn,
        },
        "es": {"enabled": es_enabled, "docs_count": es_count, "error": es_error},
    }


@app.get("/nav/search")
def nav_search(url: str, q: str, size: int = 50, redis: Redis = Depends(get_redis), es: Any = Depends(get_es)):
    norm = normalize_url(url) or url
    if es is None:
        return {"root_url": norm, "total": 0, "hits": []}
    size = max(1, min(int(size), 200))
    idx = nav_index_name()
    job_id = cast(Optional[str], redis.get(nav_job_key(norm)))
    if not job_id:
        detected = _detect_nav_job_id(es, root_url=norm)
        if detected:
            job_id = detected
            try:
                if indexed_cache_enabled():
                    redis.set(nav_job_key(norm), detected)
            except Exception:
                pass
    body = {
        "size": size,
        "query": {
            "bool": {
                "filter": [{"term": {"root_url": norm}}] + ([{"term": {"job_id": job_id}}] if job_id else []),
                "must": [
                    {
                        "simple_query_string": {
                            "query": q,
                            "fields": ["title", "path_text", "path_labeled", "url", "meta"],
                            "default_operator": "and",
                        }
                    }
                ],
            }
        },
        "_source": ["node_id", "parent_id", "node_kind", "title", "url", "path_text", "path_labeled", "meta"],
    }
    try:
        r = es.search(index=idx, body=body, request_timeout=30)
        hits = (r.get("hits") or {}).get("hits") or []
        out = [h.get("_source") for h in hits if isinstance(h.get("_source"), dict)]
        return {"root_url": norm, "total": len(out), "hits": out}
    except Exception:
        return {"root_url": norm, "total": 0, "hits": []}


@app.get("/files")
def files(url: str, q: str | None = None, limit: int = 5000, redis: Redis = Depends(get_redis)):
    norm = normalize_url(url) or url
    key = f"tree:{stable_id(norm)}"
    payload = redis_get_json(redis, key)
    if payload is None:
        raise HTTPException(status_code=404, detail="tree_not_found")
    needle = (q or "").strip().lower()

    out: list[dict[str, Any]] = []

    def walk(node: dict[str, Any], path: list[str]) -> None:
        title = str(node.get("title") or "").strip()
        if is_ignored_title(title):
            return
        t = str(node.get("type") or "")
        node_url = node.get("url")
        next_path = path + ([title] if title else [])
        if t == "file" and node_url:
            item = {"title": title, "url": node_url, "path": " / ".join(next_path)}
            if needle and needle not in (title.lower() + " " + str(node_url).lower() + " " + item["path"].lower()):
                return
            out.append(item)
            return
        for ch in node.get("children") or []:
            if isinstance(ch, dict):
                walk(ch, next_path)

    walk(payload, [])
    out = out[: max(0, min(limit, 20000))]
    return {"root_url": norm, "total": len(out), "files": out}


@app.post("/report")
def report(body: Dict[str, Any], redis: Redis = Depends(get_redis)):
    created = datetime.now(timezone.utc).isoformat()
    item = {"created_at": created, **(body or {})}
    redis.rpush("reports:tree-service", json.dumps(item, ensure_ascii=False, separators=(",", ":")))
    return {"status": "ok", "created_at": created}


@app.get("/files/status")
async def files_status(
    url: str,
    q: str | None = None,
    limit: int = 200,
    refresh: bool = False,
    redis: Redis = Depends(get_redis),
):
    norm = normalize_url(url) or url
    key = f"tree:{stable_id(norm)}"
    payload = redis_get_json(redis, key)
    if payload is None:
        raise HTTPException(status_code=404, detail="tree_not_found")

    needle = (q or "").strip().lower()
    ttl_sec = int(os.environ.get("TREE_FILEMETA_TTL_SEC", "86400"))
    timeout_ms = int(os.environ.get("TREE_FILECHECK_TIMEOUT_MS", "15000"))
    concurrency = max(1, min(int(os.environ.get("TREE_FILECHECK_CONCURRENCY", "10")), 50))

    collected: list[dict[str, Any]] = []

    def walk(node: dict[str, Any], path: list[str]) -> None:
        title = str(node.get("title") or "").strip()
        if is_ignored_title(title):
            return
        t = str(node.get("type") or "")
        node_url = node.get("url")
        next_path = path + ([title] if title else [])
        if t == "file" and node_url:
            item = {"title": title, "url": str(node_url), "path": " / ".join(next_path)}
            if needle and needle not in (item["title"].lower() + " " + item["url"].lower() + " " + item["path"].lower()):
                return
            collected.append(item)
            return
        for ch in node.get("children") or []:
            if isinstance(ch, dict):
                walk(ch, next_path)

    walk(payload, [])
    collected = collected[: max(0, min(limit, 2000))]

    sem = asyncio.Semaphore(concurrency)
    now = time.time()

    async def probe(item: dict[str, Any], client: httpx.AsyncClient) -> dict[str, Any]:
        u = item["url"]
        meta_key = f"filemeta:{stable_id(u)}"
        if not refresh:
            cached = redis_get_json(redis, meta_key)
            if isinstance(cached, dict) and isinstance(cached.get("checked_at"), (int, float)):
                if now - float(cached["checked_at"]) < ttl_sec:
                    return {**item, **cached}

        async with sem:
            try:
                r = await client.head(u, headers={"User-Agent": "tree-service/1.0"})
                status = r.status_code
                if status in (405, 501):
                    r = await client.get(u, headers={"User-Agent": "tree-service/1.0"})
                    status = r.status_code
                meta = {
                    "status_code": status,
                    "content_type": r.headers.get("content-type"),
                    "content_length": r.headers.get("content-length"),
                    "final_url": str(r.url),
                    "checked_at": now,
                    "ok": 200 <= status < 400,
                }
            except Exception as e:
                meta = {"status_code": None, "error": str(e), "checked_at": now, "ok": False}

        from .storage import redis_set_json

        redis_set_json(redis, meta_key, meta, ttl_sec=ttl_sec)
        return {**item, **meta}

    async with httpx.AsyncClient(timeout=timeout_ms / 1000, follow_redirects=True) as client:
        results = await asyncio.gather(*[probe(it, client) for it in collected])

    ok = sum(1 for r in results if r.get("ok") is True)
    return {"root_url": norm, "q": q, "total": len(results), "ok": ok, "files": results}
