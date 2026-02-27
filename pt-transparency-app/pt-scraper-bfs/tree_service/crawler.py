from __future__ import annotations

import asyncio
import os
import re
import time
from dataclasses import dataclass
from datetime import datetime
from html import escape
from typing import Any, Dict, List, Optional, Tuple, TypedDict
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup, Tag

from .crawl4ai_client import Crawl4aiClient
from .models import NodeType, TreeNode
from .storage import bulk_index, bulk_index_nav, delete_by_root_url_except_job, es_index_name, nav_index_name, redis_get_json, redis_set_json, utcnow
from .utils import absolutize, is_file_url, is_ignored_title, looks_like_file_url, normalize_url, same_scope, stable_id


def _json_log(level: str, msg: str, **fields: Any) -> None:
    payload = {"level": level, "msg": msg, "ts": datetime.utcnow().isoformat() + "Z", **fields}
    print(payload, flush=True)


def _meta_from_html(url: str, html: str) -> Tuple[str, Dict[str, Any]]:
    soup = BeautifulSoup(html, "lxml")
    title = ""
    if soup.title and soup.title.text:
        title = soup.title.text.strip()
    if not title:
        h1 = soup.find("h1")
        if h1 and h1.get_text(strip=True):
            title = h1.get_text(strip=True)
    if not title:
        p = urlparse(url)
        title = (p.path.rstrip("/").split("/")[-1] or p.netloc)[:160]

    meta: Dict[str, Any] = {"page_title": title}
    desc = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", attrs={"property": "og:description"})
    if isinstance(desc, Tag):
        content = desc.get("content")
        if isinstance(content, str) and content.strip():
            meta["anchor_text"] = content.strip()
    author = soup.find("meta", attrs={"name": "author"})
    if isinstance(author, Tag):
        content = author.get("content")
        if isinstance(content, str) and content.strip():
            meta["author"] = content.strip()
    lm = soup.find("meta", attrs={"property": "article:modified_time"}) or soup.find("meta", attrs={"name": "last-modified"})
    if isinstance(lm, Tag):
        content = lm.get("content")
        if isinstance(content, str) and content.strip():
            meta["last_modified"] = content.strip()
    return title, meta


class LinkInfo(TypedDict):
    url: str
    text: str
    meta: Dict[str, Any]


def _extract_links_with_meta(base_url: str, html: str) -> List[LinkInfo]:
    soup = BeautifulSoup(html, "lxml")
    out: List[LinkInfo] = []
    for a in soup.find_all("a"):
        if not isinstance(a, Tag):
            continue
        href = a.get("href")
        if not isinstance(href, str) or not href:
            continue
        abs_url = absolutize(base_url, href)
        if not abs_url:
            continue
        text = a.get_text(" ", strip=True)[:200]
        if is_ignored_title(text):
            continue

        meta: Dict[str, Any] = {}
        if text:
            meta["anchor_text"] = text
        title_attr = a.get("title")
        if isinstance(title_attr, str) and title_attr.strip():
            meta["link_title"] = title_attr.strip()[:300]
        aria_label = a.get("aria-label")
        if isinstance(aria_label, str) and aria_label.strip():
            meta["aria_label"] = aria_label.strip()[:300]
        download_attr = a.get("download")
        if isinstance(download_attr, str) and download_attr.strip():
            meta["download"] = download_attr.strip()[:200]
        elif download_attr is not None:
            meta["download"] = True

        data_attrs: Dict[str, Any] = {}
        for k, v in (a.attrs or {}).items():
            if not isinstance(k, str) or not k.startswith("data-"):
                continue
            if isinstance(v, str) and v.strip():
                data_attrs[k] = v.strip()[:200]
        if data_attrs:
            meta["data_attrs"] = data_attrs

        ctx_tag = a.find_parent("tr") or a.find_parent("li") or a.parent
        if isinstance(ctx_tag, Tag):
            ctx = ctx_tag.get_text(" ", strip=True)
            if isinstance(ctx, str) and ctx.strip():
                ctx = re.sub(r"\s{2,}", " ", ctx).strip()
                if ctx and ctx != text:
                    meta["context_text"] = ctx[:500]

        out.append({"url": abs_url, "text": text, "meta": meta})
    return out


def _format_labeled_path(path_titles: List[str]) -> str:
    parts: List[str] = []
    for i, t in enumerate(path_titles, start=1):
        tt = (t or "").strip()
        if not tt:
            continue
        parts.append(f"{i}° livello: {tt}")
    return " > ".join(parts)


_EXT_IN_PATH_RE = re.compile(r"(\.(?:pdf|docx?|xlsx?|od[tpds]|csv|xml|p7m|zip|7z|rar|rtf|txt))(?:$|[/?#])", re.IGNORECASE)


def _guess_file_ext(url: str) -> str | None:
    p = urlparse(url)
    m = _EXT_IN_PATH_RE.search(p.path or "")
    if not m:
        return None
    ext = (m.group(1) or "").lower().lstrip(".").strip()
    return ext or None


async def _fetch_http(url: str, timeout_ms: int) -> Tuple[str, str]:
    async with httpx.AsyncClient(timeout=timeout_ms / 1000, follow_redirects=True) as client:
        r = await client.get(url, headers={"User-Agent": "tree-service/1.0"})
        r.raise_for_status()
        return str(r.url), r.text


async def _probe_file_meta(url: str, timeout_ms: int) -> Dict[str, Any]:
    checked_at = utcnow().isoformat()
    headers = {"User-Agent": "tree-service/1.0"}
    async with httpx.AsyncClient(timeout=timeout_ms / 1000, follow_redirects=True) as client:
        status_code: int | None = None
        content_type: str | None = None
        content_length: int | None = None
        last_modified: str | None = None
        final_url: str | None = None
        ok = False
        try:
            r = await client.head(url, headers=headers)
        except Exception:
            r = await client.get(url, headers={**headers, "Range": "bytes=0-0"})
        else:
            if r.status_code in (405, 501):
                r = await client.get(url, headers={**headers, "Range": "bytes=0-0"})
        status_code = int(r.status_code)
        final_url = str(r.url)
        content_type = r.headers.get("content-type")
        cl = r.headers.get("content-length")
        if isinstance(cl, str) and cl.isdigit():
            content_length = int(cl)
        last_modified = r.headers.get("last-modified")
        ok = 200 <= status_code < 400
        return {
            "ok": ok,
            "status_code": status_code,
            "content_type": content_type,
            "content_length": content_length,
            "last_modified": last_modified,
            "final_url": final_url,
            "checked_at": checked_at,
        }


async def _probe_and_cache_filemeta(redis, urls: List[str], timeout_ms: int, ttl_sec: int, concurrency: int) -> None:
    sem = asyncio.Semaphore(max(1, concurrency))

    async def one(u: str) -> None:
        async with sem:
            try:
                meta = await _probe_file_meta(u, timeout_ms)
                redis_set_json(redis, f"filemeta:{stable_id(u)}", meta, ttl_sec=ttl_sec)
            except Exception:
                return

    await asyncio.gather(*(one(u) for u in urls))


async def _fetch_with_crawl4ai(c4a: Crawl4aiClient, url: str, timeout_ms: int) -> Optional[Tuple[str, str]]:
    try:
        data = await c4a.html(url, timeout_ms=timeout_ms)
    except Exception as e:
        _json_log("warn", "crawl4ai_fetch_error", url=url, error=str(e))
        data = None

    if isinstance(data, dict) and data.get("success") is True:
        html = data.get("html")
        final_url = data.get("url") if isinstance(data.get("url"), str) else None
        if isinstance(html, str) and html.strip():
            u0 = final_url or url
            try:
                if len(_extract_links_with_meta(u0, html)) > 0:
                    return u0, html
            except Exception:
                return u0, html

    for filter_type in ("raw", "fit"):
        try:
            data2 = await c4a.md_with_filter(url, timeout_ms=timeout_ms, filter_type=filter_type)
        except Exception:
            continue
        if not isinstance(data2, dict) or data2.get("success") is False:
            continue
        md = data2.get("markdown")
        if not isinstance(md, str) or not md.strip():
            continue
        links = _extract_links_from_markdown(md)
        if not links:
            continue
        html2 = _html_from_links(url, links)
        final_url2 = data2.get("url") if isinstance(data2.get("url"), str) else None
        return (final_url2 or url), html2

    return None


_MD_LINK_RE = re.compile(r"\[([^\]]+?)\]\((https?://[^)\s]+)\)")
_BARE_URL_RE = re.compile(r"(?<!\()https?://[^\s)>\]]+")


def _extract_links_from_markdown(md: str) -> List[Tuple[str, str]]:
    out: List[Tuple[str, str]] = []
    seen: set[str] = set()

    for text, href in _MD_LINK_RE.findall(md):
        u = normalize_url(href) or href
        if u in seen:
            continue
        seen.add(u)
        t = (text or "").strip()[:200]
        if is_ignored_title(t):
            continue
        out.append((u, t))

    if not out:
        for href in _BARE_URL_RE.findall(md):
            u = normalize_url(href) or href
            if u in seen:
                continue
            seen.add(u)
            out.append((u, u))

    return out


def _html_from_links(url: str, links: List[Tuple[str, str]]) -> str:
    title = escape((urlparse(url).netloc or url)[:160])
    parts = [f"<html><head><title>{title}</title></head><body>"]
    for href, text in links:
        parts.append(f'<a href="{escape(href)}">{escape(text) if text else escape(href)}</a><br/>')
    parts.append("</body></html>")
    return "".join(parts)


def _quick_link_count(html: str) -> int:
    if not html:
        return 0
    return html.lower().count("<a ")


def _should_use_crawl4ai(url: str) -> bool:
    hosts = os.environ.get("TREE_PLAYWRIGHT_HOSTS", "www.anticorruzione.it,anticorruzione.it").strip()
    if not hosts:
        return False
    netloc = urlparse(url).netloc.lower()
    for h in [x.strip().lower() for x in hosts.split(",") if x.strip()]:
        if h and h in netloc:
            return True
    return False


def _is_priority_child(anchor_text: str, child_url: str) -> bool:
    keywords_raw = os.environ.get("TREE_PRIORITY_KEYWORDS", "bilancio preventivo e consuntivo,bilancio,bilanci").strip()
    if not keywords_raw:
        return False
    hay = (anchor_text or "").strip().lower() + " " + (child_url or "").lower()
    for k in [x.strip().lower() for x in keywords_raw.split(",") if x.strip()]:
        if k and k in hay:
            return True
    return False


@dataclass
class CrawlResult:
    tree: TreeNode
    docs_indexed: int
    visited_pages: int
    failed: int


async def crawl_tree(
    *,
    job_id: str,
    root_url: str,
    max_pages: int,
    depth_limit: int,
    throttle_ms: int,
    resume: bool,
    index: bool,
    redis,
    es,
    c4a: Crawl4aiClient,
) -> CrawlResult:
    cache_ttl_sec = int(os.environ.get("TREE_CACHE_TTL_SEC", "86400"))
    timeout_ms = int(os.environ.get("TREE_FETCH_TIMEOUT_MS", "20000"))

    root_norm = normalize_url(root_url) or root_url
    root_id = stable_id(root_norm)
    root = TreeNode(title="Amministrazione Trasparente", url=root_norm, type=NodeType.page, children=[], meta={"page_title": "Amministrazione Trasparente"})

    q_key = f"job:{job_id}:queue"
    v_key = f"job:{job_id}:visited"
    nodes_key = f"job:{job_id}:nodes"
    dlq_key = f"job:{job_id}:dlq"
    latest_key = "tree:last_job"
    nav_job_key = f"nav:last_job:{stable_id(root_norm)}"
    nav_refresh_ok_key = f"nav:last_refresh_ok:{stable_id(root_norm)}"
    nav_refresh_error_key = f"nav:last_error:{stable_id(root_norm)}"
    nav_refresh_warning_key = f"nav:last_warning:{stable_id(root_norm)}"
    nav_refresh_inflight_key = f"nav:refresh_inflight:{stable_id(root_norm)}"
    navtree_key = f"navtree:{stable_id(root_norm)}"
    navtree_meta_key = f"navtree_meta:{stable_id(root_norm)}"

    if not resume:
        redis.delete(q_key, v_key, nodes_key, dlq_key)
        redis.delete(f"tree:{stable_id(root_norm)}", navtree_key, navtree_meta_key)
        redis.rpush(q_key, json_dumps({"url": root_norm, "parent": root_id, "depth": 0, "is_root": True}))
        redis.sadd(v_key, root_norm)
        redis.hset(
            nodes_key,
            root_id,
            json_dumps({"title": root.title, "url": root.url, "type": root.type.value, "meta": root.meta, "parent_id": None, "depth": 0}),
        )
    redis.set(latest_key, job_id)
    if index:
        try:
            redis.setex(nav_refresh_inflight_key, 7200, job_id)
        except Exception:
            pass

    visited_pages = 0
    failed = 0
    indexed_count = 0
    _json_log(
        "info",
        "crawl_started",
        job_id=job_id,
        root_url=root_norm,
        max_pages=max_pages,
        depth_limit=depth_limit,
        throttle_ms=throttle_ms,
        resume=resume,
        index=index,
    )

    while visited_pages < max_pages:
        item_raw = redis.lpop(q_key)
        if not item_raw:
            break
        item = json_loads(item_raw)
        url = item["url"]
        parent_id = item["parent"]
        depth = int(item["depth"])
        is_root = bool(item.get("is_root", False))
        if depth >= depth_limit:
            continue
        if depth == 0:
            parent_id = None
        host = urlparse(url).netloc.lower()
        cb_key = f"cb:{host}"
        cb = redis_get_json(redis, cb_key) or {}
        open_until = float(cb.get("open_until", 0.0) or 0.0)
        if open_until > time.time():
            failed += 1
            redis.rpush(dlq_key, json_dumps({"url": url, "error": "circuit_open"}))
            continue

        cache_key = f"pagecache:{stable_id(url)}"
        cached = redis_get_json(redis, cache_key) if resume else None
        final_url = url
        html = None
        if cached and isinstance(cached, dict) and isinstance(cached.get("html"), str):
            final_url = cached.get("final_url") or url
            html = cached.get("html")
        if html is None:
            last_err: Exception | None = None
            for attempt in range(0, 3):
                http_res: Optional[Tuple[str, str]] = None
                c4a_res: Optional[Tuple[str, str]] = None
                try:
                    http_res = await _fetch_http(url, timeout_ms)
                except Exception as e:
                    last_err = e
                    http_res = None

                def score(res: Optional[Tuple[str, str]]) -> int:
                    if res is None:
                        return -1
                    u0, h0 = res
                    s = 0
                    for li in _extract_links_with_meta(u0, h0):
                        child_url = li["url"]
                        if same_scope(root_norm, child_url) or looks_like_file_url(child_url):
                            s += 1
                    return s

                http_score = score(http_res)
                c4a_score = -1
                if _should_use_crawl4ai(url):
                    min_http_score = int(os.environ.get("TREE_HTTP_MIN_SCORE_FOR_SKIP_C4A", "20"))
                    if http_res is None or http_score < min_http_score:
                        c4a_res = await _fetch_with_crawl4ai(c4a, url, timeout_ms)
                        c4a_score = score(c4a_res)

                chosen: Optional[Tuple[str, str]] = None
                chosen_source = "http"
                if c4a_score > http_score:
                    chosen = c4a_res
                    chosen_source = "crawl4ai"
                else:
                    chosen = http_res
                    chosen_source = "http"

                if chosen is None:
                    await asyncio.sleep((2**attempt) * 0.5)
                    continue
                final_url, html = chosen
                last_err = None
                redis_set_json(redis, cache_key, {"final_url": final_url, "html": html, "source": chosen_source}, ttl_sec=cache_ttl_sec)
                if cb.get("failures"):
                    redis_set_json(redis, cb_key, {"failures": 0, "open_until": 0.0}, ttl_sec=300)
                break
            if last_err is not None:
                failed += 1
                failures = int(cb.get("failures", 0) or 0) + 1
                open_until = 0.0
                if failures >= 5:
                    open_until = time.time() + 60.0
                redis_set_json(redis, cb_key, {"failures": failures, "open_until": open_until}, ttl_sec=300)
                redis.rpush(dlq_key, json_dumps({"url": url, "error": str(last_err)}))
                continue
            if cb.get("failures"):
                redis_set_json(redis, cb_key, {"failures": 0, "open_until": 0.0}, ttl_sec=300)

        if html is None:
            failed += 1
            redis.rpush(dlq_key, json_dumps({"url": url, "error": "empty_html"}))
            continue
        canon_final_url = normalize_url(final_url) or final_url
        final_url = canon_final_url

        visited_pages += 1
        title, meta = _meta_from_html(final_url, html)
        current_id = root_id if depth == 0 else stable_id(final_url)
        if depth > 0:
            try:
                existing_raw = redis.hget(nodes_key, current_id)
                if existing_raw:
                    existing = json_loads(existing_raw)
                    existing_title = str(existing.get("title") or "").strip()
                    if existing_title and not is_ignored_title(existing_title):
                        netloc = urlparse(final_url).netloc.lower()
                        computed = (title or "").strip().lower()
                        if not computed or computed == netloc:
                            title = existing_title
                            if isinstance(meta, dict):
                                meta["page_title"] = existing_title
            except Exception:
                pass
        redis.hset(
            nodes_key,
            current_id,
            json_dumps({"title": title, "url": final_url, "type": "page", "meta": meta, "parent_id": parent_id, "depth": depth}),
        )

        links = _extract_links_with_meta(final_url, html)
        docs_to_index: List[Dict[str, Any]] = []
        accepted = 0
        dropped_scope = 0

        for link in links:
            child_url = link["url"]
            anchor_text = link["text"]
            link_meta = link.get("meta") or {}
            in_scope = same_scope(root_norm, child_url)
            child_type = NodeType.file if looks_like_file_url(child_url) else NodeType.page
            if not in_scope and child_type == NodeType.page:
                dropped_scope += 1
                continue
            child_id = stable_id(child_url)
            already = redis.sismember(v_key, child_url)
            if not already:
                redis.sadd(v_key, child_url)
                redis.hset(
                    nodes_key,
                    child_id,
                    json_dumps(
                        {
                            "title": anchor_text or (urlparse(child_url).path.split("/")[-1] or child_url),
                            "url": child_url,
                            "type": "file" if child_type == NodeType.file else "page",
                            "meta": link_meta if isinstance(link_meta, dict) and link_meta else ({"page_title": anchor_text} if anchor_text else None),
                            "parent_id": current_id,
                            "depth": depth + 1,
                        }
                    ),
                )
                if child_type == NodeType.page:
                    payload = json_dumps({"url": child_url, "parent": current_id, "depth": depth + 1, "is_root": False})
                    if _is_priority_child(anchor_text, child_url):
                        redis.lpush(q_key, payload)
                    else:
                        redis.rpush(q_key, payload)
            accepted += 1

            if index:
                docs_to_index.append(
                    {
                        "job_id": job_id,
                        "root_url": root_norm,
                        "node_id": child_id,
                        "parent_id": current_id,
                        "type": child_type.value,
                        "url": child_url,
                        "canonical_url": child_url,
                        "depth": depth + 1,
                        "title": anchor_text or child_url,
                        "description": None,
                        "author": None,
                        "last_modified": None,
                        "fetched_at": utcnow().isoformat(),
                    }
                )

        if index:
            docs_to_index.append(
                {
                    "job_id": job_id,
                    "root_url": root_norm,
                    "node_id": current_id,
                    "parent_id": parent_id,
                    "type": NodeType.page.value,
                    "url": final_url,
                    "canonical_url": final_url,
                    "depth": depth,
                    "title": title,
                    "description": meta.get("anchor_text") if isinstance(meta, dict) else None,
                    "author": meta.get("author") if isinstance(meta, dict) else None,
                    "last_modified": meta.get("last_modified") if isinstance(meta, dict) else None,
                    "fetched_at": utcnow().isoformat(),
                }
            )
            indexed_count += bulk_index(es, docs_to_index)

        if depth == 0:
            _json_log(
                "info",
                "root_processed",
                job_id=job_id,
                url=final_url,
                extracted_links=len(links),
                accepted_children=accepted,
                dropped_out_of_scope=dropped_scope,
            )

        await asyncio.sleep(throttle_ms / 1000)

    tree_key = f"tree:{stable_id(root_norm)}"
    tree_obj = build_tree_from_redis(redis, nodes_key, root_norm)
    redis_set_json(redis, tree_key, tree_obj, ttl_sec=cache_ttl_sec)
    if index:
        try:
            enabled_raw = (os.environ.get("TREE_FILEMETA_PROBE_ENABLED", "true") or "").strip().lower()
            probe_enabled = enabled_raw in {"1", "true", "yes", "on"}
            if probe_enabled:
                probe_limit = int(os.environ.get("TREE_FILEMETA_PROBE_LIMIT", "500"))
                probe_timeout_ms = int(os.environ.get("TREE_FILEMETA_PROBE_TIMEOUT_MS", "15000"))
                probe_concurrency = int(os.environ.get("TREE_FILEMETA_PROBE_CONCURRENCY", "10"))
                filemeta_ttl = int(os.environ.get("TREE_FILEMETA_TTL_SEC", "3600"))
                probe_budget_sec = int(os.environ.get("TREE_FILEMETA_PROBE_BUDGET_SEC", "30"))
                file_urls: set[str] = set()

                def collect_files(node: Dict[str, Any]) -> None:
                    t = str(node.get("type") or "")
                    u = node.get("url")
                    if t == NodeType.file.value and u:
                        file_urls.add(str(u))
                        return
                    for ch in node.get("children") or []:
                        if isinstance(ch, dict):
                            collect_files(ch)

                collect_files(tree_obj)
                urls_list = list(file_urls)
                if probe_limit > 0:
                    urls_list = urls_list[:probe_limit]
                try:
                    await asyncio.wait_for(
                        _probe_and_cache_filemeta(redis, urls_list, probe_timeout_ms, filemeta_ttl, probe_concurrency),
                        timeout=max(1, probe_budget_sec),
                    )
                except asyncio.TimeoutError:
                    pass

            nav_docs = build_nav_docs_from_tree(job_id, root_norm, tree_obj, redis=redis)
            indexed_count += bulk_index_nav(es, nav_docs)
            try:
                delete_by_root_url_except_job(es, index=nav_index_name(), root_url=root_norm, keep_job_id=job_id)
                delete_by_root_url_except_job(es, index=es_index_name(), root_url=root_norm, keep_job_id=job_id)
            except Exception:
                try:
                    redis.set(nav_refresh_warning_key, json_dumps({"ts": utcnow().isoformat(), "stage": "es_cleanup", "job_id": job_id}))
                except Exception:
                    pass
            redis.set(nav_job_key, job_id)
            redis.set(nav_refresh_ok_key, utcnow().isoformat())
            redis.delete(nav_refresh_error_key)
            redis.delete(nav_refresh_inflight_key)
            redis.delete(navtree_key, navtree_meta_key)
        except Exception as e:
            _json_log("error", "nav_index_failed", job_id=job_id, root_url=root_norm, err=str(e))
            try:
                redis.set(nav_refresh_error_key, json_dumps({"ts": utcnow().isoformat(), "stage": "nav_index", "job_id": job_id, "err": str(e)}))
            except Exception:
                pass
            try:
                redis.delete(nav_refresh_inflight_key)
            except Exception:
                pass

    _json_log(
        "info",
        "crawl_finished",
        job_id=job_id,
        root_url=root_norm,
        visited_pages=visited_pages,
        failed=failed,
        indexed=indexed_count,
    )

    return CrawlResult(tree=TreeNode.model_validate(tree_obj), docs_indexed=indexed_count, visited_pages=visited_pages, failed=failed)


def json_dumps(v: Any) -> str:
    import json
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def json_loads(s: str) -> Any:
    import json
    return json.loads(s)


def build_tree_from_redis(redis, nodes_key: str, root_url: str) -> Dict[str, Any]:
    """
    Reconstructs the hierarchical tree from the flat node storage in Redis.
    Uses recursive building with cycle detection and flattens ignored titles.
    """
    raw_nodes: Dict[str, str] = redis.hgetall(nodes_key) or {}
    nodes: Dict[str, Dict[str, Any]] = {}
    children_by_parent: Dict[str, List[str]] = {}
    root_norm = normalize_url(root_url) or root_url
    root_id = stable_id(root_norm)

    for node_id, raw in raw_nodes.items():
        try:
            d = json.loads(raw)
            nodes[node_id] = d
            parent = d.get("parent_id")
            if parent:
                children_by_parent.setdefault(parent, []).append(node_id)
        except Exception:
            continue

    visited_tree = set()

    def make_node(node_id: str) -> Optional[Dict[str, Any]]:
        if node_id in visited_tree:
            return None
        
        d = nodes.get(node_id)
        if not d:
            return None
            
        visited_tree.add(node_id)
        
        title = (d.get("title") or "").strip()
        node_type = d.get("type") or "page"
        
        # If title is ignored (e.g. "-"), we don't want this node but we want its children
        if is_ignored_title(title):
            # We don't return a node, but we return its children to be merged by the caller
            # This is handled in make_children
            visited_tree.remove(node_id)
            return None

        out = {
            "id": node_id,
            "title": title or "(senza titolo)",
            "url": d.get("url"),
            "type": node_type,
        }
        meta = d.get("meta")
        if meta:
            out["meta"] = meta
        
        # Recursively build children
        children = make_children(node_id)
        if children:
            out["children"] = children
            
        visited_tree.remove(node_id)
        return out

    def make_children(parent_id: str) -> List[Dict[str, Any]]:
        out_children: List[Dict[str, Any]] = []
        
        # Sort children: first pages, then files, then by title
        child_ids = children_by_parent.get(parent_id, [])
        child_ids.sort(key=lambda cid: (
            nodes.get(cid, {}).get("type", "page") != "page", # Pages first
            (nodes.get(cid, {}).get("title") or "").strip().lower()
        ))
        
        for cid in child_ids:
            d = nodes.get(cid, {})
            title = (d.get("title") or "").strip()
            
            if is_ignored_title(title):
                # Flatten: skip this node and take its children directly
                out_children.extend(make_children(cid))
            else:
                node = make_node(cid)
                if node:
                    out_children.append(node)
        
        return out_children

    # Construct the root
    root_data = nodes.get(root_id) or {}
    root_title = (root_data.get("title") or "Amministrazione Trasparente").strip()
    
    return {
        "id": root_id,
        "title": root_title,
        "url": root_norm,
        "type": "page",
        "meta": root_data.get("meta") or {"page_title": root_title},
        "children": make_children(root_id),
    }


def build_nav_docs_from_tree(job_id: str, root_norm: str, tree_obj: Dict[str, Any], redis=None) -> List[Dict[str, Any]]:
    fetched_at = utcnow().isoformat()

    def node_id_for(kind: str, url: str | None, path_titles: List[str]) -> str:
        u = str(url or "").strip()
        if u:
            return stable_id(root_norm + "|" + kind + "|" + u)
        return stable_id(root_norm + "|" + kind + "|" + " / ".join(path_titles))

    docs: List[Dict[str, Any]] = []
    root_title = str(tree_obj.get("title") or "Amministrazione Trasparente").strip() or "Amministrazione Trasparente"

    def walk(node: Dict[str, Any], *, parent_id: str | None, path_titles: List[str], depth: int) -> None:
        title = str(node.get("title") or "").strip() or (path_titles[-1] if path_titles else "")
        url = node.get("url")
        meta = node.get("meta")
        node_type = str(node.get("type") or "page")
        kind = "file" if node_type == NodeType.file.value else "category"
        current_id = node_id_for(kind, url if isinstance(url, str) else None, path_titles)

        merged_meta: Dict[str, Any] = {}
        if isinstance(meta, dict):
            merged_meta.update(meta)

        if kind == "file":
            file_url = str(url or "").strip()
            if redis is not None and file_url:
                try:
                    cached = redis_get_json(redis, f"filemeta:{stable_id(file_url)}")
                    if isinstance(cached, dict):
                        for k, v in cached.items():
                            if isinstance(k, str) and k and v is not None:
                                merged_meta[f"http_{k}"] = v
                except Exception:
                    pass
            ext = _guess_file_ext(file_url)
            if ext:
                merged_meta.setdefault("file_ext", ext)

        docs.append(
            {
                "job_id": job_id,
                "root_url": root_norm,
                "node_id": current_id,
                "parent_id": parent_id,
                "node_kind": kind,
                "url": url if isinstance(url, str) else None,
                "depth": max(0, int(depth)),
                "title": title,
                "fetched_at": fetched_at,
                "path_titles": path_titles,
                "path_text": " / ".join(path_titles),
                "path_labeled": _format_labeled_path(path_titles),
                "meta": merged_meta or None,
            }
        )

        for ch in node.get("children") or []:
            if not isinstance(ch, dict):
                continue
            ch_title = str(ch.get("title") or "").strip()
            if is_ignored_title(ch_title):
                walk(ch, parent_id=current_id, path_titles=path_titles, depth=depth + 1)
                continue
            next_path = path_titles + ([ch_title] if ch_title else [])
            walk(ch, parent_id=current_id, path_titles=next_path if next_path else path_titles, depth=depth + 1)

    walk(tree_obj, parent_id=None, path_titles=[root_title], depth=0)
    return docs
