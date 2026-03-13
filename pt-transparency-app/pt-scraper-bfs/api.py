from fastapi import FastAPI, HTTPException, Query, Depends, Response, Request, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import logging
import uuid
import os
import httpx
from datetime import datetime, timezone
import asyncio
import json
import re
import base64
from pathlib import Path
import importlib
import hashlib
from urllib.parse import urlparse
import publishing as pub

from ai_service import DocumentExtractor, GroqClient

from tree_service.auth import require_auth
from tree_service.crawl4ai_client import make_crawl4ai_client
from tree_service.crawler import crawl_tree
from tree_service.models import CrawlTreeRequest, CrawlTreeResponse
from tree_service.storage import make_es, make_redis, nav_index_name
from tree_service.utils import normalize_url

from ipa import IPAService

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Document text cache (disk-based) – avoids re-downloading external documents
# ---------------------------------------------------------------------------
_DOC_TEXT_CACHE_DIR = Path(os.environ.get("DOC_TEXT_CACHE_DIR", "/tmp/doc_text_cache"))
_DOC_TEXT_CACHE_DIR.mkdir(parents=True, exist_ok=True)

def _doc_cache_key(url: str) -> str:
    return hashlib.sha256(url.encode()).hexdigest()

def _doc_cache_get(url: str) -> dict | None:
    """Return cached extracted-doc dict or None."""
    p = _DOC_TEXT_CACHE_DIR / (_doc_cache_key(url) + ".json")
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return None

def _doc_cache_set(url: str, doc: dict) -> None:
    """Persist extracted-doc dict to disk."""
    p = _DOC_TEXT_CACHE_DIR / (_doc_cache_key(url) + ".json")
    try:
        p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass

async def cached_fetch_and_extract(extractor: DocumentExtractor, url: str) -> dict:
    """fetch_and_extract with disk cache – never re-downloads the same URL."""
    cached = _doc_cache_get(url)
    if cached is not None:
        logger.info("doc_text_cache HIT  url=%s", url[:120])
        return cached
    logger.info("doc_text_cache MISS url=%s – downloading", url[:120])
    doc = await extractor.fetch_and_extract(url)
    _doc_cache_set(url, doc)
    return doc

class AnalyzeRequest(BaseModel):
    url: str

class PDFRAGFile(BaseModel):
    link: str
    text: str | None = None

class PDFRAGRequest(BaseModel):
    files: List[PDFRAGFile]
    question: str | None = None


class BilancioDatasetRequest(BaseModel):
    url: str
    title: str | None = None
    pa_id: str | None = None

def _pt_backend_base_url() -> str:
    v = os.environ.get("PT_PLATFORM_API_URL")
    if v:
        return v
    return os.environ.get("TREE_SERVICE_URL") or "http://localhost:8002"

def _pt_backend_headers() -> Dict[str, str]:
    token = os.environ.get("TREE_SERVICE_TOKEN", "internal")
    if os.environ.get("PT_PLATFORM_API_URL"):
        return {}
    return {"Authorization": f"Bearer {token}"}

def _tree_service_base_url() -> str:
    v = (os.environ.get("TREE_SERVICE_URL") or "").strip()
    if v:
        return v
    if os.environ.get("PT_PLATFORM_API_URL"):
        return "http://tree-service:8002"
    return "http://localhost:8002"

def _tree_service_headers() -> Dict[str, str]:
    token = os.environ.get("TREE_SERVICE_TOKEN", "internal")
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    }

def _rag_service_base_url() -> str:
    return (os.environ.get("RAG_SERVICE_URL") or "http://localhost:18090").rstrip("/")

def _rag_service_headers() -> Dict[str, str]:
    token = (os.environ.get("RAG_SERVICE_TOKEN") or "internal").strip()
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
    }

def _normalize_http_url(raw: str) -> str:
    v = (raw or "").strip()
    if not v:
        return ""
    v = v.strip("`\"' \t\r\n")
    if v.startswith("http://") or v.startswith("https://"):
        return v
    return "https://" + v.lstrip("/")

def _is_local_llm_base_url(v: str) -> bool:
    u = (v or "").strip().lower()
    if not u:
        return False
    return "llm-gateway" in u or "127.0.0.1:8088" in u or "localhost:8088" in u


def _llm_error_msg(exc: Exception, *, base_url: str = "") -> str:
    """Messaggio di errore chiaro: distingue chiamata diretta Groq vs llm-gateway."""
    base = (base_url or os.environ.get("GROQ_API_BASE_URL") or "").strip()
    err = str(exc)
    if _is_local_llm_base_url(base):
        return f"Errore modello AI (llm-gateway → Groq): {err}"
    return f"Errore Groq: {err}"


def _publishing_schemas_root() -> Path:
    raw = (os.environ.get("PUBLISHING_SCHEMAS_DIR") or "/publishing-schemas").strip()
    return Path(raw).expanduser().resolve()


def _publishing_schema_id(rel_path: str) -> str:
    b = rel_path.encode("utf-8")
    return base64.urlsafe_b64encode(b).decode("ascii").rstrip("=")


def _publishing_schema_rel_path(schema_id: str) -> str:
    s = (schema_id or "").strip()
    if not s:
        raise ValueError("missing_id")
    pad = "=" * ((4 - (len(s) % 4)) % 4)
    b = base64.urlsafe_b64decode((s + pad).encode("ascii"))
    return b.decode("utf-8")


def _safe_join_under_root(root: Path, rel_path: str) -> Path:
    rel = (rel_path or "").lstrip("/\\")
    p = (root / rel).resolve()
    root_resolved = root.resolve()
    if root_resolved == p or str(p).startswith(str(root_resolved) + os.sep):
        return p
    raise ValueError("path_traversal")


def _is_json_schema(obj: Any) -> bool:
    if not isinstance(obj, dict):
        return False
    schema_uri = obj.get("$schema")
    if not isinstance(schema_uri, str) or "json-schema.org" not in schema_uri:
        return False
    if "type" not in obj:
        return False
    return True


def _schema_key_from_filename(name: str) -> str:
    n = (name or "").strip().lower()
    if not n:
        return ""
    if n.endswith(".schema.json"):
        n = n[: -len(".schema.json")]
    elif n.endswith(".json"):
        n = n[: -len(".json")]
    m = re.match(r"^(art\d+(?:-bis)?)\b", n)
    if m:
        return m.group(1)
    return n.split("-", 1)[0] if "-" in n else n


def _publishing_schema_rules() -> Dict[str, Any]:
    raw = (os.environ.get("PUBLISHING_SCHEMA_RULES_JSON") or "").strip()
    if not raw:
        return {}
    try:
        obj = json.loads(raw)
    except Exception:
        return {}
    return obj if isinstance(obj, dict) else {}


def _should_try_schema_for_file(*, schema_key: str, file_name: str, full_scan: bool, rules: Dict[str, Any]) -> bool:
    if full_scan:
        return True
    key = (schema_key or "").strip().lower()
    if not key:
        return False
    fname = (file_name or "").lower()
    rule = rules.get(key) if isinstance(rules, dict) else None
    if isinstance(rule, dict):
        rx = rule.get("file_name_regex")
        if isinstance(rx, str) and rx:
            try:
                return re.search(rx, fname) is not None
            except Exception:
                return key in fname
    return key in fname


def _jsonschema_error_summary(err: Any) -> str:
    parts: list[str] = []
    try:
        if err.path:
            parts.append("/" + "/".join([str(p) for p in list(err.path)[:8]]))
    except Exception:
        pass
    msg = (err.message or "").strip()
    if msg:
        parts.append(msg)
    return ": ".join([p for p in parts if p]) or "validation_error"


def _validate_against_schema(*, schema_obj: Any, instance_obj: Any, max_errors: int = 5) -> tuple[bool, list[str]]:
    try:
        jsonschema = importlib.import_module("jsonschema")
    except Exception:
        return False, ["jsonschema_not_available"]
    try:
        v = jsonschema.Draft7Validator(schema_obj)
    except Exception:
        return False, ["invalid_schema"]
    errors: list[str] = []
    try:
        for e in sorted(v.iter_errors(instance_obj), key=lambda x: str(x.path)):
            errors.append(_jsonschema_error_summary(e))
            if len(errors) >= max_errors:
                break
    except Exception:
        return False, ["validation_failed"]
    return len(errors) == 0, errors


def _load_json_file(path: Path) -> tuple[bool, Any, str]:
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except Exception:
        try:
            raw = path.read_text(encoding="utf-8-sig", errors="replace")
        except Exception:
            return False, None, "unreadable"
    try:
        return True, json.loads(raw), ""
    except Exception:
        return False, None, "invalid_json"


def _iter_publishing_files(root: Path) -> list[Path]:
    out: list[Path] = []
    if not root.exists() or not root.is_dir():
        return out
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if p.name.startswith("."):
            continue
        out.append(p)
    return out


def _parse_schema_version(name: str) -> tuple[str, tuple[int, ...]]:
    """Extract (base_key, version_tuple) from a schema filename.

    Example: 'art13-v2.0.0.schema.json' -> ('art13', (2, 0, 0))
    If no version is found, returns version (0,) so the schema is still usable.
    """
    import re as _re
    m = _re.search(r"-v(\d+(?:\.\d+)*)\.", name)
    if m:
        ver = tuple(int(x) for x in m.group(1).split("."))
        base = name[: m.start()]
    else:
        ver = (0,)
        base = name.split(".")[0]
    return base, ver


def _list_publication_schemas(root: Path, *, keep_all_versions: bool = False) -> list[dict[str, Any]]:
    """List JSON schemas found under *root*.

    When *keep_all_versions* is False (default), only the **latest** version of
    each article key is returned (e.g. art13-v2.0.0 wins over art13-v0.0.0 and
    art13-v1.0.0).
    """
    raw: list[dict[str, Any]] = []
    for p in _iter_publishing_files(root):
        if p.suffix.lower() != ".json":
            continue
        ok, obj, err = _load_json_file(p)
        if not ok:
            continue
        if not pub.is_json_schema(obj):
            continue
        rel = str(p.relative_to(root))
        base_key, ver = _parse_schema_version(p.name)
        raw.append(
            {
                "id": _publishing_schema_id(rel),
                "path": rel,
                "name": p.name,
                "key": pub.schema_key_from_filename(p.name),
                "title": obj.get("title") if isinstance(obj, dict) else "",
                "schema": obj,
                "_base_key": base_key,
                "_version": ver,
            }
        )

    if keep_all_versions:
        for s in raw:
            s.pop("_base_key", None)
            s.pop("_version", None)
        return raw

    # Keep only the latest version per base_key
    best: dict[str, dict[str, Any]] = {}
    for s in raw:
        bk = s["_base_key"]
        if bk not in best or s["_version"] > best[bk]["_version"]:
            best[bk] = s
    schemas = list(best.values())
    for s in schemas:
        s.pop("_base_key", None)
        s.pop("_version", None)
    return schemas


def _evaluate_publication_data_files() -> dict[str, Any]:
    root = _publishing_schemas_root()
    schemas = _list_publication_schemas(root)
    rules = _publishing_schema_rules()
    full_scan = (os.environ.get("PUBLISHING_FULL_SCAN") or "").strip().lower() in {"1", "true", "yes", "on"}
    results: list[dict[str, Any]] = []
    for p in _iter_publishing_files(root):
        rel = str(p.relative_to(root))
        ext = p.suffix.lower()
        rec: dict[str, Any] = {
            "id": _publishing_schema_id(rel),
            "path": rel,
            "name": p.name,
            "ext": ext,
            "size_bytes": int(p.stat().st_size),
            "json_valid": False,
            "is_json_schema": False,
            "matches": [],
            "errors": [],
        }
        if ext != ".json":
            rec["errors"].append("unsupported_extension")
            results.append(rec)
            continue
        ok, obj, err = _load_json_file(p)
        if not ok:
            rec["errors"].append(err or "invalid_json")
            results.append(rec)
            continue
        rec["json_valid"] = True
        rec["is_json_schema"] = pub.is_json_schema(obj)
        if rec["is_json_schema"]:
            rec["errors"].append("is_schema_definition")
            results.append(rec)
            continue
        for s in schemas:
            key = str(s.get("key") or "")
            if not _should_try_schema_for_file(schema_key=key, file_name=p.name, full_scan=full_scan, rules=rules):
                continue
            valid, errs = _validate_against_schema(schema_obj=s.get("schema"), instance_obj=obj, max_errors=4)
            if valid:
                rec["matches"].append({"schema_id": s.get("id"), "schema_path": s.get("path"), "schema_title": s.get("title"), "schema_key": key})
        results.append(rec)
    return {"root": str(root), "schemas_count": len(schemas), "files": results}


def _schema_keys_from_branch_hint(text: str) -> list[str]:
    t = (text or "").lower()
    if not t:
        return []
    out: list[str] = []
    if re.search(r"\bart\.?\s*13\b", t) or re.search(r"art13(?=[^0-9a-z]|$)", t):
        out.append("art13")
    if re.search(r"\bart\.?\s*31\b", t) or re.search(r"art31(?=[^0-9a-z]|$)", t):
        out.append("art31")
    if re.search(r"\bart\.?\s*4\s*[- ]?\s*bis\b", t) or re.search(r"art4\s*bis(?=[^0-9a-z]|$)", t) or re.search(r"art4-bis(?=[^0-9a-z]|$)", t) or re.search(r"art4bis(?=[^0-9a-z]|$)", t):
        out.append("art4-bis")
    return out


def _publishing_detect_ext(url: str, title: str) -> str:
    return pub.detect_ext(url, title)


def _publishing_schema_keys(branch_hint: str, url: str, title: str) -> list[str]:
    return pub.schema_keys(branch_hint, url, title)


async def _fetch_json_from_url(url: str) -> tuple[bool, Any, str, str]:
    raw = (url or "").strip()
    if raw.startswith("/"):
        port = str(os.environ.get("PORT") or "8080").strip() or "8080"
        u = f"http://127.0.0.1:{port}{raw}"
    else:
        u = _normalize_http_url(raw)
        if re.match(r"^https?://(localhost|127\\.0\\.0\\.1|host\\.docker\\.internal):18081/", u, flags=re.IGNORECASE):
            port = str(os.environ.get("PORT") or "8080").strip() or "8080"
            u = re.sub(r":18081/", f":{port}/", u, count=1, flags=re.IGNORECASE)
            u = u.replace("host.docker.internal", "127.0.0.1")
    if not u:
        return False, None, "missing_url", ""
    max_bytes = int(os.environ.get("PUBLISHING_MAX_JSON_BYTES", "5242880"))
    timeout_sec = float(os.environ.get("PUBLISHING_DOWNLOAD_TIMEOUT_SEC", "30"))
    try:
        async with httpx.AsyncClient(timeout=timeout_sec, follow_redirects=True) as client:
            r = await client.get(u, headers={"Accept": "application/json,text/plain;q=0.9,*/*;q=0.1"})
            r.raise_for_status()
            ct = (r.headers.get("content-type") or "").split(";")[0].strip().lower()
            data = r.content or b""
    except httpx.HTTPStatusError as e:
        return False, None, f"http_{int(e.response.status_code) if e.response is not None else 500}", ""
    except Exception:
        return False, None, "download_failed", ""
    if len(data) > max_bytes:
        return False, None, "file_too_large", ct
    if not (u.lower().endswith(".json") or ct in {"application/json", "application/schema+json"} or ct.endswith("+json")):
        return False, None, "not_json", ct
    try:
        text = data.decode("utf-8", errors="replace")
        obj = json.loads(text)
        return True, obj, "", ct
    except Exception:
        return False, None, "invalid_json", ct


def _evaluate_publishing_schema_file(root: Path, file_path: Path) -> Dict[str, Any]:
    rel_path = str(file_path.relative_to(root))
    rec: Dict[str, Any] = {
        "id": _publishing_schema_id(rel_path),
        "path": rel_path,
        "name": file_path.name,
        "ext": file_path.suffix.lower(),
        "size_bytes": int(file_path.stat().st_size),
        "json_valid": False,
        "is_json_schema": False,
        "compatible": False,
        "reasons": [],
        "title": "",
        "schema_id": "",
        "schema_uri": "",
    }

    if rec["ext"] != ".json":
        rec["reasons"].append("not_json_extension")
        return rec

    try:
        raw = file_path.read_text(encoding="utf-8")
    except Exception:
        try:
            raw = file_path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            rec["reasons"].append("unreadable")
            return rec

    try:
        obj = json.loads(raw)
    except Exception:
        rec["reasons"].append("invalid_json")
        return rec

    rec["json_valid"] = True
    rec["is_json_schema"] = pub.is_json_schema(obj)
    if not rec["is_json_schema"]:
        rec["reasons"].append("not_json_schema")
        return rec

    schema_uri = obj.get("$schema")
    schema_id = obj.get("$id") or obj.get("id")
    title = obj.get("title")
    rec["schema_uri"] = schema_uri if isinstance(schema_uri, str) else ""
    rec["schema_id"] = schema_id if isinstance(schema_id, str) else ""
    rec["title"] = title if isinstance(title, str) else ""

    if not rec["title"]:
        rec["reasons"].append("missing_title")
    if obj.get("type") not in {"object", "array"}:
        rec["reasons"].append("unsupported_root_type")

    has_props = isinstance(obj.get("properties"), dict)
    has_defs = isinstance(obj.get("definitions"), dict) or isinstance(obj.get("$defs"), dict)
    if not (has_props or has_defs):
        rec["reasons"].append("missing_properties_or_definitions")

    rec["compatible"] = len(rec["reasons"]) == 0
    return rec


def _list_publishing_schema_files() -> List[Dict[str, Any]]:
    root = _publishing_schemas_root()
    if not root.exists() or not root.is_dir():
        return []
    out: List[Dict[str, Any]] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        if p.name.startswith("."):
            continue
        try:
            out.append(_evaluate_publishing_schema_file(root, p))
        except Exception:
            continue
    return out

def _parse_it_number(s: str) -> float | None:
    t = (s or "").strip()
    if not t:
        return None
    t = t.replace("€", "").strip()
    t = t.replace(".", "").replace(",", ".")
    try:
        return float(t)
    except Exception:
        return None

async def _derive_root_url(ipa_service: IPAService, pa_id: str) -> str:
    admin = ipa_service.find_by_code(pa_id)
    if not admin:
        raise HTTPException(status_code=404, detail="PA not found")
    url = (admin.transparency_url or "").strip()
    if not url:
        try:
            url = await ipa_service.discover_transparency_url(pa_id)
        except Exception:
            url = ""
    if not url:
        base = _normalize_http_url(admin.website or "").rstrip("/")
        if base:
            url = base + "/amministrazione-trasparente/"
    url = _normalize_http_url(url)
    if not url:
        raise HTTPException(status_code=422, detail="Missing root url")
    return url


def _tree_has_files(tree: dict) -> bool:
    """Check if a tree dict contains any file-type nodes (recursively)."""
    if not isinstance(tree, dict):
        return False
    if (tree.get("type") or "").lower() == "file":
        return True
    for child in tree.get("children", []):
        if _tree_has_files(child):
            return True
    return False


def _generate_alt_transparency_urls(root_url: str) -> list[str]:
    """Generate alternative transparency URLs for the same domain.

    Italian PA sites may host transparency pages at different paths:
      /amministrazione-trasparente , /trasparenza , /it/amministrazione-trasparente , etc.
    The IPA database may reference a different path than the one actually crawled.
    """
    from urllib.parse import urlparse, urlunparse

    parsed = urlparse(root_url)
    if not parsed.netloc:
        return []

    # Normalize: strip trailing slash and known transparency suffixes
    path = parsed.path.rstrip("/")
    transparency_paths = [
        "/amministrazione-trasparente",
        "/trasparenza",
        "/it/amministrazione-trasparente",
        "/web/it/amministrazione-trasparente.page",
    ]

    alts = []
    for tp in transparency_paths:
        candidate = urlunparse((parsed.scheme, parsed.netloc, tp, "", "", ""))
        norm = _normalize_http_url(candidate)
        if norm and norm != root_url and norm != root_url.rstrip("/"):
            alts.append(norm)

    # Also try domain/amministrazione-trasparente if path is something else entirely
    base = f"{parsed.scheme}://{parsed.netloc}"
    for suffix in ["/amministrazione-trasparente", "/amministrazione-trasparente/"]:
        candidate = base + suffix
        norm = _normalize_http_url(candidate)
        if norm and norm not in alts and norm != root_url and norm != root_url.rstrip("/"):
            alts.append(norm)

    return alts

def _extract_doc_type(url: str) -> str:
    u = (url or "").lower()
    for ext in (".pdf", ".docx", ".doc", ".xlsx", ".xls", ".csv", ".xml", ".p7m", ".zip"):
        if ext in u:
            return ext.lstrip(".")
    return "file"

def _compact_bilancio_text(text: str, *, max_chars: int, max_lines: int) -> str:
    lines = [ln.strip() for ln in (text or "").splitlines()]
    out: list[str] = []
    for ln in lines:
        if not ln:
            continue
        out.append(ln)
        if len(out) >= max(1, int(max_lines)):
            break
    s = "\n".join(out).strip()
    if len(s) > max(1, int(max_chars)):
        s = s[: int(max_chars)]
    return s.strip()

def _select_bilancio_context(text: str, *, max_chars: int) -> str:
    max_chars = max(2000, int(max_chars))
    raw_lines = (text or "").splitlines()
    lines = [ln.strip() for ln in raw_lines if (ln or "").strip()]
    if not lines:
        return ""

    kw = re.compile(
        r"\b(bilancio|consuntiv|preventiv|entrate|spese|titolo|missione|programma|totale|corrente|capitale|investiment|personale|trasferiment|interess|tribut)\b",
        re.IGNORECASE,
    )
    num = re.compile(r"(?:(?:\d{1,3}(?:\.\d{3})+)|\d+)(?:,\d+)?%?|€", re.IGNORECASE)

    keep_idx: set[int] = set()
    for i, ln in enumerate(lines):
        if len(ln) < 3:
            continue
        k = bool(kw.search(ln))
        nums = len(num.findall(ln))
        if k or nums >= 2:
            for j in range(max(0, i - 2), min(len(lines), i + 3)):
                keep_idx.add(j)

    if not keep_idx:
        return _compact_bilancio_text("\n".join(lines), max_chars=max_chars, max_lines=350)

    selected = [lines[i] for i in sorted(keep_idx)]
    s = "\n".join(selected).strip()
    if len(s) > max_chars:
        s = s[:max_chars].rstrip()
    return s

def _extract_competenza_from_total_line(line: str) -> float | None:
    ln = (line or "").replace("\xa0", " ").strip()
    if not ln:
        return None
    nums = re.findall(r"(?:(?:\d{1,3}(?:\.\d{3})+)|\d+)(?:,\d+)?", ln)
    vals = []
    for n in nums:
        v = _parse_it_number(n)
        if v is not None:
            vals.append(v)
    if not vals:
        return None
    if len(vals) >= 2:
        return vals[-2]
    return vals[-1]

def _fix_broken_decimals(text: str) -> str:
    """Fix pdfplumber broken numbers: '83.282.511 , 7 8' → '83.282.511,78'"""
    return re.sub(
        r'(\d)\s*,\s*(\d)\s+(\d)',
        r'\1,\2\3',
        text or "",
    )


def _extract_totals(text: str) -> Dict[str, float]:
    t = _fix_broken_decimals((text or "").replace("\xa0", " "))
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in t.splitlines() if (ln or "").strip()]
    out: Dict[str, float] = {}
    # --- Strategy 1: classic "TOTALE E.x / U.x" lines -----------------------
    for ln in lines:
        m = re.match(r"^TOTALE\s+([EU])\.(\d)(?:\.(\d{2}))?\s", ln, re.IGNORECASE)
        if not m:
            continue
        prefix = m.group(1).upper()
        main = m.group(2)
        sub = m.group(3)
        code = f"{prefix}.{main}" if sub is None else f"{prefix}.{main}.{sub}"
        v = _extract_competenza_from_total_line(ln)
        if v is None:
            continue
        prev = out.get(code)
        if prev is None or v > prev:
            out[code] = v
    if out:
        return out
    # --- Strategy 2: ANAC-style "U.1 Spese correnti 18.782.118,00..." lines
    #     These appear once per missione; we SUM across all missioni.
    sums: Dict[str, float] = {}
    for ln in lines:
        m = re.match(r"^([EU])\.(\d)(?:\.(\d{2}))?\s", ln)
        if not m:
            continue
        prefix = m.group(1).upper()
        main = m.group(2)
        sub = m.group(3)
        code = f"{prefix}.{main}" if sub is None else f"{prefix}.{main}.{sub}"
        v = _extract_competenza_from_total_line(ln)
        if v is not None and v > 0:
            sums[code] = sums.get(code, 0.0) + v
    if sums:
        return sums
    # --- Strategy 3: Rendiconto format – "Totale N" lines with Entrate/Spese sections
    #     Section markers: "1 Entrate correnti" vs "1 Spese correnti".
    #     Numbers may come from pdfplumber with broken decimals (already fixed above).
    section: str = ""  # "E" or "U"
    rendiconto: Dict[str, float] = {}
    _E_MARKERS = {"entrate correnti", "entrate tributar", "entrate extratribut", "entrate in conto"}
    _U_MARKERS = {"spese correnti", "spese in conto"}
    for ln in lines:
        ll = ln.lower()
        if any(mk in ll for mk in _E_MARKERS) and not ll.startswith("totale"):
            section = "E"
        elif any(mk in ll for mk in _U_MARKERS) and not ll.startswith("totale"):
            section = "U"
        if not section:
            continue
        # Match "Totale N" where N is a single digit (top-level titolo)
        m = re.match(r"^Totale\s+(\d)(?:\s|$)", ln)
        if not m:
            # Also match "Totale N.N" for sub-macroaggregato (U.1.01 etc.)
            m2 = re.match(r"^Totale\s+(\d)\.(\d{1,2})(?:\s|$)", ln)
            if m2 and section == "U":
                main = m2.group(1)
                sub = m2.group(2).zfill(2)
                code = f"U.{main}.{sub}"
                v = _extract_competenza_from_total_line(ln)
                if v is not None and v > 0:
                    prev = rendiconto.get(code)
                    if prev is None or v > prev:
                        rendiconto[code] = v
            continue
        main = m.group(1)
        code = f"{section}.{main}"
        v = _extract_competenza_from_total_line(ln)
        if v is not None and v > 0:
            prev = rendiconto.get(code)
            if prev is None or v > prev:
                rendiconto[code] = v
    if rendiconto:
        return rendiconto
    return out

def _build_bilancio_dataset_from_totals(*, totals: Dict[str, float], url: str, title: str, pa_id: str, year: str) -> Dict[str, Any] | None:
    e1 = totals.get("E.1")
    e2 = totals.get("E.2")
    e3 = totals.get("E.3")
    e4 = totals.get("E.4")
    e5 = totals.get("E.5")
    u1 = totals.get("U.1")
    u2 = totals.get("U.2")
    has_entrate = bool(e1 or e2 or e3 or e4 or e5)
    has_uscite = bool(u1 and u2)
    # Need at least expenses to produce anything useful
    if not has_uscite:
        return None

    entrate_map = {
        "Tributarie": e1 or 0.0,
        "Trasferimenti": e2 or 0.0,
        "Extratributarie": e3 or 0.0,
        "Alienazioni e patrimonio": e4 or 0.0,
        "Prestiti": e5 or 0.0,
    }
    entrate_tot = sum(entrate_map.values())
    if entrate_tot > 0:
        entrate_vals = [round((entrate_map[k] / entrate_tot) * 100, 2) for k in ["Tributarie", "Trasferimenti", "Extratributarie", "Alienazioni e patrimonio", "Prestiti"]]
        altre_e = max(0.0, entrate_tot - sum(entrate_map.values()))
        entrate_vals.append(round((altre_e / entrate_tot) * 100, 2))
    else:
        entrate_vals = [None, None, None, None, None, None]

    totale_spesa = float(u1) + float(u2)
    if totale_spesa <= 0:
        return None

    personale = totals.get("U.1.01") or 0.0
    imposte = totals.get("U.1.02") or 0.0
    beni_serv = totals.get("U.1.03") or 0.0
    trasfer = totals.get("U.1.04") or 0.0
    interessi = totals.get("U.1.07") or 0.0
    invest = float(u2)
    known_sum = personale + imposte + beni_serv + trasfer + interessi
    if known_sum > 0 and known_sum > float(u1) > 0:
        scale = float(u1) / known_sum
        personale *= scale
        imposte *= scale
        beni_serv *= scale
        trasfer *= scale
        interessi *= scale
        known_sum = float(u1)
    altre_corr = max(0.0, float(u1) - known_sum)

    spesa_vals = [
        round((personale / totale_spesa) * 100, 2) if totale_spesa > 0 else None,
        round((beni_serv / totale_spesa) * 100, 2) if totale_spesa > 0 else None,
        round((trasfer / totale_spesa) * 100, 2) if totale_spesa > 0 else None,
        round((interessi / totale_spesa) * 100, 2) if totale_spesa > 0 else None,
        round((imposte / totale_spesa) * 100, 2) if totale_spesa > 0 else None,
        0.0,
        round((altre_corr / totale_spesa) * 100, 2) if totale_spesa > 0 else None,
        round((invest / totale_spesa) * 100, 2) if totale_spesa > 0 else None,
    ]

    spesa_corr_pct = round((float(u1) / totale_spesa) * 100, 2)
    spesa_cap_pct = round((float(u2) / totale_spesa) * 100, 2)

    entrate_corr = float((e1 or 0.0) + (e2 or 0.0) + (e3 or 0.0))
    saldo_vals: list[float | None] = [None, None, None]
    if entrate_corr > 0:
        spese_corr_pct = round((float(u1) / entrate_corr) * 100, 2)
        saldo_pct = round(((entrate_corr - float(u1)) / entrate_corr) * 100, 2)
        saldo_vals = [100.0, -spese_corr_pct, saldo_pct]

    personale_quote = round((personale / float(u1)) * 100, 2) if float(u1) > 0 else None
    rigidita = round(((personale + interessi) / float(u1)) * 100, 2) if float(u1) > 0 else None
    onere = round((interessi / entrate_corr) * 100, 2) if entrate_corr > 0 else None

    trasfer_pct = round(((e2 or 0.0) / entrate_tot) * 100, 2) if entrate_tot > 0 else None

    dataset: Dict[str, Any] = {
        "meta": {"url": url, "title": title, "pa_id": pa_id},
        "charts": {
            "spesa_macro_common_size": {
                "chart": "bar",
                "x_labels": ["Personale", "Beni e servizi", "Trasferimenti", "Interessi", "Imposte e tributi", "Ammortamenti", "Altre correnti", "Investimenti (conto capitale)"],
                "values_pct": spesa_vals,
                "unit": "pct",
            },
            "entrate_macro_common_size": {
                "chart": "bar",
                "x_labels": ["Tributarie", "Trasferimenti", "Extratributarie", "Alienazioni e patrimonio", "Prestiti", "Altre"],
                "values_pct": entrate_vals,
                "unit": "pct",
            },
            "corrente_vs_capitale_common_size": {"chart": "pie", "labels": ["Spesa corrente", "Spesa in conto capitale"], "values_pct": [spesa_corr_pct, spesa_cap_pct], "unit": "pct"},
            "personale_quote": {"chart": "line", "x_labels": [year], "series": [personale_quote], "unit": "pct"},
            "rigidita_spesa": {"chart": "line", "x_labels": [year], "series": [rigidita], "unit": "pct"},
            "saldo_corrente": {"chart": "waterfall", "x_labels": ["Entrate correnti", "Spese correnti", "Saldo corrente"], "values_pct": saldo_vals, "unit": "pct"},
            "onere_finanziario": {"chart": "line", "x_labels": [year], "series": [onere], "unit": "pct"},
            "kpi_heatmap": {
                "chart": "heatmap",
                "x_labels": [year],
                "y_labels": ["% Investimenti / Spesa Totale", "% Personale / Spesa Corrente", "% Spesa Rigida / Spesa Corrente", "% Saldo Corrente / Entrate Correnti", "% Interessi / Entrate Correnti", "% Trasferimenti / Entrate Totali"],
                "values_pct": [[spesa_cap_pct, personale_quote, rigidita, saldo_vals[2], onere, trasfer_pct]],
                "unit": "pct",
            },
        },
        "data_quality": {
            "missing_fields": [] if has_entrate else ["entrate"],
            "notes": [
                "Valori calcolati automaticamente da righe TOTALE E./U."
                + ("" if has_entrate else " (Solo sezione Uscite disponibile, grafici Entrate non disponibili)")
            ],
            "confidence": 0.85 if has_entrate else 0.65,
        },
    }
    return dataset


def _extract_json_from_llm(raw: str) -> Any:
    s = (raw or "").strip()
    if not s:
        raise ValueError("empty_llm_output")
    # Rimuovi eventuali blocchi markdown ```json ... ```
    for prefix in ("```json", "```JSON", "```"):
        if s.startswith(prefix):
            s = s[len(prefix) :].strip()
            break
    if s.endswith("```"):
        s = s[:-3].strip()
    try:
        return json.loads(s)
    except Exception:
        pass
    i = s.find("{")
    j = s.rfind("}")
    if i >= 0 and j > i:
        snippet = s[i : j + 1]
        return json.loads(snippet)
    raise ValueError("invalid_json")

def _coerce_list(v: Any) -> list:
    return v if isinstance(v, list) else []

def _sanitize_bilancio_dataset(dataset: Any, *, url: str, title: str, pa_id: str) -> Dict[str, Any]:
    if not isinstance(dataset, dict):
        raise ValueError("invalid_dataset_not_object")
    out: Dict[str, Any] = dict(dataset)
    out["meta"] = {"url": (url or "").strip(), "title": (title or "").strip(), "pa_id": (pa_id or "").strip()}

    charts = out.get("charts")
    if not isinstance(charts, dict):
        raise ValueError("invalid_dataset_missing_charts")

    dq = out.get("data_quality")
    if not isinstance(dq, dict):
        dq = {"missing_fields": [], "notes": [], "confidence": 0.0}
        out["data_quality"] = dq
    missing_fields = dq.get("missing_fields")
    notes = dq.get("notes")
    if not isinstance(missing_fields, list):
        missing_fields = []
        dq["missing_fields"] = missing_fields
    if not isinstance(notes, list):
        notes = []
        dq["notes"] = notes

    def note(msg: str) -> None:
        if msg and msg not in notes:
            notes.append(msg)

    def ensure_len_list(name: str, labels_key: str, values_key: str) -> None:
        c = charts.get(name)
        if not isinstance(c, dict):
            return
        labels = _coerce_list(c.get(labels_key))
        vals = _coerce_list(c.get(values_key))
        if labels and len(vals) != len(labels):
            c[values_key] = [None] * len(labels)
            note(f"{name}: lunghezze incoerenti, valori azzerati")

    ensure_len_list("spesa_macro_common_size", "x_labels", "values_pct")
    ensure_len_list("entrate_macro_common_size", "x_labels", "values_pct")
    ensure_len_list("personale_quote", "x_labels", "series")
    ensure_len_list("rigidita_spesa", "x_labels", "series")

    pie = charts.get("corrente_vs_capitale_common_size")
    if isinstance(pie, dict):
        vals = _coerce_list(pie.get("values_pct"))
        if vals and len(vals) != 2:
            pie["values_pct"] = [None, None]
            note("corrente_vs_capitale_common_size: valori incoerenti, azzerati")

    wf = charts.get("saldo_corrente")
    if isinstance(wf, dict):
        vals = _coerce_list(wf.get("values_pct"))
        if vals and len(vals) != 3:
            wf["values_pct"] = [None, None, None]
            note("saldo_corrente: valori incoerenti, azzerati")

    hm = charts.get("kpi_heatmap")
    if isinstance(hm, dict):
        x = _coerce_list(hm.get("x_labels"))
        y = _coerce_list(hm.get("y_labels"))
        v = hm.get("values_pct")
        if isinstance(v, list) and v and all(not isinstance(r, list) for r in v):
            if x and y and len(v) == len(y) and len(x) == 1:
                hm["values_pct"] = [v]
            else:
                hm["values_pct"] = []
                note("kpi_heatmap: formato valori non valido, azzerati")
        vv = hm.get("values_pct")
        if isinstance(vv, list) and vv and all(isinstance(r, list) for r in vv) and x and y:
            ok = len(vv) == len(x) and all(len(r) == len(y) for r in vv if isinstance(r, list))
            if not ok:
                hm["values_pct"] = []
                note("kpi_heatmap: dimensioni incoerenti, azzerati")

    return out


def _bilancio_dataset_prompt(*, url: str, title: str, pa_id: str, text: str) -> str:
    template = {
        "meta": {"url": url, "title": title, "pa_id": pa_id},
        "charts": {
            "spesa_macro_common_size": {"chart": "bar", "x_labels": [], "values_pct": [], "unit": "pct"},
            "entrate_macro_common_size": {"chart": "bar", "x_labels": [], "values_pct": [], "unit": "pct"},
            "corrente_vs_capitale_common_size": {"chart": "pie", "labels": ["Spesa corrente", "Spesa in conto capitale"], "values_pct": [None, None], "unit": "pct"},
            "personale_quote": {"chart": "line", "x_labels": [], "series": [], "unit": "pct"},
            "rigidita_spesa": {"chart": "line", "x_labels": [], "series": [], "unit": "pct"},
            "saldo_corrente": {"chart": "waterfall", "x_labels": ["Entrate correnti", "Spese correnti", "Saldo corrente"], "values_pct": [None, None, None], "unit": "pct"},
            "onere_finanziario": {"chart": "line", "x_labels": [], "series": [], "unit": "pct"},
            "kpi_heatmap": {"chart": "heatmap", "x_labels": [], "y_labels": [], "values_pct": [], "unit": "pct"},
        },
        "data_quality": {"missing_fields": [], "notes": [], "confidence": 0.0},
    }
    return (
        "Sei un analista esperto di bilanci della Pubblica Amministrazione italiana.\n"
        "Devi estrarre i dati necessari per generare un set fisso di 8 grafici (common-size e KPI).\n\n"
        "REGOLE DI OUTPUT (OBBLIGATORIE):\n"
        "1) Restituisci SOLO JSON valido. NIENTE Markdown, NIENTE ```json, NIENTE testo prima o dopo.\n"
        "2) Usa ESATTAMENTE la struttura e le chiavi del template. Non aggiungere o rimuovere chiavi.\n"
        "3) Valori percentuali: numeri 0-100. Se un dato non è ricavabile, usa null (non 0).\n"
        "4) Includi SEMPRE tutte le voci previste nell'ordine indicato, anche se null.\n"
        "5) Per documenti multi-anno: x_labels = [\"2022\", \"2023\", ...]. Per singolo anno: x_labels = [\"2024\"] o simile.\n\n"
        "FORMATO NUMERI ITALIANO: migliaia con punto (1.234.567), decimali con virgola (12,34).\n"
        "Esempi: 18.782.118,00 = 18782118; 45,5% = 45.5.\n\n"
        "MAPPATURA CLASSIFICAZIONE CONTABILE:\n"
        "- Spesa: U.1 = Spesa corrente (include U.1.01 Personale, U.1.02 Imposte, U.1.03 Beni e servizi, U.1.04 Trasferimenti, U.1.07 Interessi); U.2 = Spesa in conto capitale.\n"
        "- Entrate: E.1 Tributarie, E.2 Trasferimenti, E.3 Extratributarie, E.4 Alienazioni/patrimonio, E.5 Prestiti.\n"
        "- Entrate correnti = E.1 + E.2 + E.3. Spesa totale = U.1 + U.2.\n\n"
        "TASSONOMIA FISSA (nomi ESATTI, ordine ESATTO):\n"
        "Spesa macro: [\"Personale\", \"Beni e servizi\", \"Trasferimenti\", \"Interessi\", \"Imposte e tributi\", \"Ammortamenti\", \"Altre correnti\", \"Investimenti (conto capitale)\"]\n"
        "Entrate macro: [\"Tributarie\", \"Trasferimenti\", \"Extratributarie\", \"Alienazioni e patrimonio\", \"Prestiti\", \"Altre\"]\n"
        "Corrente vs Capitale: [\"Spesa corrente\", \"Spesa in conto capitale\"]\n"
        "KPI heatmap (y_labels, ordine): [\"% Investimenti / Spesa Totale\", \"% Personale / Spesa Corrente\", \"% Spesa Rigida / Spesa Corrente\", \"% Saldo Corrente / Entrate Correnti\", \"% Interessi / Entrate Correnti\", \"% Trasferimenti / Entrate Totali\"]\n\n"
        "DEFINIZIONI:\n"
        "- Common-size spesa: ogni macro-voce / (U.1+U.2) * 100.\n"
        "- Common-size entrate: ogni macro-voce / Entrate Totali * 100.\n"
        "- Rigidità: (Personale + Interessi) / U.1 * 100.\n"
        "- Saldo corrente: (Entrate Correnti - U.1) / Entrate Correnti * 100.\n"
        "- Onere finanziario: Interessi / Entrate Correnti * 100.\n"
        "- KPI heatmap values_pct: matrice [[v1,v2,v3,v4,v5,v6]] per un anno, o una riga per anno.\n\n"
        "Se il testo è incompleto: compila ciò che puoi, metti null per il resto, e aggiungi in data_quality.notes una breve spiegazione.\n\n"
        "JSON template (compila, non modificare chiavi):\n"
        f"{json.dumps(template, ensure_ascii=False)}\n\n"
        "Testo estratto dal documento:\n"
        f"{text}\n"
    )

def _get_meta_str(meta: Any, key: str) -> str:
    if not isinstance(meta, dict):
        return ""
    v = meta.get(key)
    if v is None:
        return ""
    if isinstance(v, str):
        return v.strip()
    return str(v).strip()

def create_app(ipa_service: IPAService, lifespan=None) -> FastAPI:
    from fastapi.middleware.cors import CORSMiddleware

    app = FastAPI(title="PT-Scraper BFS", version="1.0.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Initialize clients
    redis = make_redis()
    es = make_es()
    c4a = make_crawl4ai_client()

    # ------------------------------------------------------------------
    # HTML page routes (served before StaticFiles mount)
    # ------------------------------------------------------------------
    from fastapi.responses import FileResponse as _FileResponse

    @app.get("/trasparenza")
    async def trasparenza_page():
        return _FileResponse("web/trasparenza.html")

    @app.get("/api/features")
    async def get_features():
        rag_enabled = (os.environ.get("FEATURE_RAG_ENABLED", "true") or "").strip().lower() not in {"0", "false", "no", "off"}
        return {"rag_enabled": rag_enabled, "features": ["BFS Crawling", "Deep Structure Extraction", "Tree Building"]}

    # ------------------------------------------------------------------
    # Download proxy – streams the remote document back to the browser
    # ------------------------------------------------------------------
    @app.get("/api/download")
    async def download_proxy(url: str = Query(..., description="Remote document URL")):
        """Proxy-download a remote document so the browser can open/save it."""
        timeout_sec = int(os.environ.get("DOWNLOAD_PROXY_TIMEOUT_SEC", "30"))
        _CONTENT_TYPE_MAP = {
            ".pdf": "application/pdf",
            ".csv": "text/csv",
            ".xls": "application/vnd.ms-excel",
            ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            ".doc": "application/msword",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ".xml": "application/xml",
            ".json": "application/json",
            ".zip": "application/zip",
            ".p7m": "application/pkcs7-mime",
        }
        try:
            async with httpx.AsyncClient(timeout=timeout_sec, follow_redirects=True) as client:
                resp = await client.get(url)
                resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise HTTPException(status_code=502, detail=f"Remote server returned {exc.response.status_code}")
        except Exception as exc:
            raise HTTPException(status_code=502, detail=f"Failed to fetch document: {exc}")

        # Determine content type – prefer upstream header, fall back to extension
        ct = resp.headers.get("content-type", "").split(";")[0].strip()
        if not ct or ct == "application/octet-stream":
            ext = os.path.splitext(urlparse(url).path)[1].lower()
            ct = _CONTENT_TYPE_MAP.get(ext, "application/octet-stream")

        # Try to extract a filename for Content-Disposition
        fname = os.path.basename(urlparse(url).path) or "document"
        headers = {
            "Content-Disposition": f'inline; filename="{fname}"',
            "Content-Type": ct,
        }
        return Response(content=resp.content, media_type=ct, headers=headers)

    @app.get("/api/administrations")
    async def search_administrations(q: str = Query("", description="Search query"), limit: int = Query(10, description="Limit results")):
        results = ipa_service.search(query=q, limit=limit)
        return {"data": results, "total": len(results)}

    @app.get("/api/pas")
    async def list_pas(limit: int = Query(50000, description="Limit results")):
        results = ipa_service.search(query="", limit=limit)
        return [{"id": a.code, "name": a.name} for a in results if a and getattr(a, "code", None)]

    @app.get("/api/administrations/{code}")
    async def get_administration(code: str):
        admin = ipa_service.find_by_code(code)
        if not admin:
            raise HTTPException(status_code=404, detail="Administration not found")
        
        # Proactively discover transparency URL if missing
        if not admin.transparency_url:
            await ipa_service.discover_transparency_url(code)
            
        return {"data": admin}

    @app.get("/api/pa/{code}/transparency-url")
    async def get_pa_transparency_url(code: str):
        admin = ipa_service.find_by_code(code)
        if not admin:
            raise HTTPException(status_code=404, detail="PA not found")
        url = await ipa_service.discover_transparency_url(code)
        return {"url": url}

    @app.post("/api/pa/{pa_id}/crawl", response_model=CrawlTreeResponse)
    async def start_crawl(pa_id: str, req: CrawlTreeRequest):
        base_url = _tree_service_base_url()
        path = "/crawl"
        payload = req.dict()
        if "url" in payload:
            payload["url"] = str(payload["url"])
        
        async with httpx.AsyncClient(timeout=600.0) as client:
            try:
                response = await client.post(
                    f"{base_url}{path}",
                    json=payload,
                    headers=_tree_service_headers(),
                )
                response.raise_for_status()
                return response.json()
            except httpx.HTTPStatusError as e:
                logger.error(f"Tree service returned error {e.response.status_code}: {e.response.text}")
                raise HTTPException(status_code=e.response.status_code, detail=f"Tree service error: {e.response.text}")
            except Exception as e:
                logger.error(f"Error calling tree-service: {e}")
                raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

    @app.get("/api/pa/{pa_id}/structure")
    async def get_structure(pa_id: str, response: Response, url: str | None = None, fresh: bool = False, schema: str | None = None):
        response.headers["Cache-Control"] = "no-store"
        root_url = _normalize_http_url(url or "")
        if not root_url:
            root_url = await _derive_root_url(ipa_service, pa_id)
        root_url = root_url.rstrip("/")

        base_url = _tree_service_base_url()
        headers = _tree_service_headers()
        max_pages = int(os.environ.get("TREEVIEW_MAX_PAGES", "30"))
        depth_limit = int(os.environ.get("TREEVIEW_DEPTH_LIMIT", "4"))
        throttle_ms = int(os.environ.get("TREEVIEW_THROTTLE_MS", "120"))
        crawl_index = (os.environ.get("TREE_CRAWL_INDEX", "true") or "").strip().lower() not in {"0", "false", "no", "off"}
        crawl_timeout_sec = int(os.environ.get("TREE_CRAWL_TIMEOUT_SEC", "600"))
        tree_schema = (schema or os.environ.get("TREEVIEW_SCHEMA", "tabella1") or "").strip().lower()
        if tree_schema not in {"default", "raw", "tabella1"}:
            tree_schema = "tabella1"

        async with httpx.AsyncClient(timeout=60.0) as client:
            try:
                r = await client.get(
                    f"{base_url}/tree/indexed",
                    params={"url": root_url, "fresh": bool(fresh), "schema": tree_schema},
                    headers=headers,
                )
                if r.status_code == 200:
                    tree = r.json()
                    # If tree has no file nodes, try alternative URLs on the same domain
                    if not _tree_has_files(tree):
                        alt_urls = _generate_alt_transparency_urls(root_url)
                        for alt_url in alt_urls:
                            try:
                                r_alt = await client.get(
                                    f"{base_url}/tree/indexed",
                                    params={"url": alt_url, "fresh": bool(fresh), "schema": tree_schema},
                                    headers=headers,
                                )
                                if r_alt.status_code == 200:
                                    alt_tree = r_alt.json()
                                    if _tree_has_files(alt_tree):
                                        logger.info(f"URL fallback: {root_url} -> {alt_url} (found files)")
                                        return alt_tree
                            except Exception:
                                continue
                    return tree

                crawl_req = {
                    "url": root_url,
                    "max_pages": max_pages,
                    "depth_limit": depth_limit,
                    "throttle_ms": throttle_ms,
                    "resume": False,
                    "index": crawl_index,
                }
                r2 = await client.post(
                    f"{base_url}/crawl",
                    json=crawl_req,
                    headers=headers,
                    timeout=float(crawl_timeout_sec),
                )
                if r2.status_code >= 400:
                    raise HTTPException(status_code=r2.status_code, detail=f"Tree service error: {r2.text}")

                last_err: str | None = None
                for _ in range(5):
                    r3 = await client.get(
                        f"{base_url}/tree",
                        params={"url": root_url},
                        headers=headers,
                    )
                    if r3.status_code == 200:
                        return r3.json()
                    if r3.status_code != 404:
                        raise HTTPException(status_code=r3.status_code, detail=f"Tree service error: {r3.text}")
                    last_err = r3.text
                    await asyncio.sleep(1.0)

                raise HTTPException(status_code=502, detail=f"Tree service error: {last_err or 'tree_not_ready'}")
            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Error getting structure from tree-service: {e}")
                raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")

    @app.get("/api/pa/{pa_id}/files")
    async def get_files(pa_id: str, url: str, q: str | None = None, limit: int = 5000):
        root_norm = normalize_url(url) or url
        size = max(1, min(5000, int(limit)))

        def _build_files_query(root_url_val: str) -> dict[str, Any]:
            fq: dict[str, Any] = {
                "size": size,
                "track_total_hits": True,
                "sort": [{"fetched_at": "desc"}],
                "_source": ["title", "url", "node_kind", "meta", "fetched_at", "path_text", "path_labeled"],
                "query": {
                    "bool": {
                        "filter": [
                            {"term": {"root_url": root_url_val}},
                            {"term": {"node_kind": "file"}},
                        ],
                    }
                },
            }
            q_norm = (q or "").strip()
            if q_norm:
                fq["query"]["bool"]["must"] = [
                    {
                        "multi_match": {
                            "query": q_norm,
                            "fields": [
                                "title",
                                "url",
                                "path_text",
                                "path_labeled",
                                "meta.anchor_text",
                                "meta.context_text",
                                "meta.link_title",
                                "meta.aria_label",
                            ],
                        }
                    }
                ]
            return fq

        def _run_files_query(root_url_val: str):
            fq = _build_files_query(root_url_val)
            return es.options(request_timeout=15).search(index=nav_index_name(), body=fq)

        def _extract_files(r):
            hits = (((r.get("hits") or {}).get("hits")) or [])
            out = []
            for h in hits:
                src = h.get("_source") or {}
                u = (src.get("url") or "").strip()
                if not u:
                    continue
                t = (src.get("title") or "").strip() or u
                meta = src.get("meta") if isinstance(src.get("meta"), dict) else {}
                out.append(
                    {
                        "title": t,
                        "url": u,
                        "node_kind": "file",
                        "meta": meta,
                        "path_text": src.get("path_text"),
                        "path_labeled": src.get("path_labeled"),
                    }
                )
            return out

        try:
            r = _run_files_query(root_norm)
            out = _extract_files(r)
            # URL fallback: if no files found, try alternative transparency URLs
            if not out:
                for alt_url in _generate_alt_transparency_urls(root_norm):
                    try:
                        r_alt = _run_files_query(alt_url)
                        out_alt = _extract_files(r_alt)
                        if out_alt:
                            logger.info(f"Files URL fallback: {root_norm} -> {alt_url} (found {len(out_alt)} files)")
                            return out_alt
                    except Exception:
                        continue
            return out
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Elasticsearch error: {str(e)}")

    @app.get("/api/pa/{pa_id}/analysis/strategic")
    async def analysis_strategic(pa_id: str, theme: str = Query("Bilanci"), limit: int = Query(500, ge=1, le=5000)):
        if theme.lower() != "bilanci":
            raise HTTPException(status_code=400, detail="Unsupported theme")
        root_url = await _derive_root_url(ipa_service, pa_id)
        root_norm = normalize_url(root_url) or root_url

        def _build_strategic_query(root_url_val: str) -> dict[str, Any]:
            return {
                "size": int(limit),
                "track_total_hits": True,
                "sort": [{"fetched_at": "desc"}],
                "_source": ["title", "url", "node_kind", "type", "meta", "fetched_at", "path_text", "path_titles", "path_labeled"],
                "query": {
                    "bool": {
                        "filter": [
                            {"term": {"root_url": root_url_val}},
                            {"term": {"node_kind": "file"}},
                        ],
                        "should": [
                            {"match": {"title": {"query": "Bilancio"}}},
                            {"match": {"meta.tag": {"query": "Bilancio"}}},
                            {"match": {"meta.tags": {"query": "Bilancio"}}},
                        ],
                        "minimum_should_match": 1,
                    }
                },
            }

        index = nav_index_name()
        try:
            r = es.options(request_timeout=15).search(index=index, body=_build_strategic_query(root_norm))
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Elasticsearch error: {str(e)}")

        hits = (((r.get("hits") or {}).get("hits")) or [])
        # URL fallback: if no hits, try alternative transparency URLs
        if not hits:
            for alt_url in _generate_alt_transparency_urls(root_norm):
                try:
                    r_alt = es.options(request_timeout=15).search(index=index, body=_build_strategic_query(alt_url))
                    alt_hits = (((r_alt.get("hits") or {}).get("hits")) or [])
                    if alt_hits:
                        logger.info(f"Strategic URL fallback: {root_norm} -> {alt_url} (found {len(alt_hits)} hits)")
                        hits = alt_hits
                        root_norm = alt_url
                        break
                except Exception:
                    continue

        hits = (((r.get("hits") or {}).get("hits")) or [])
        items = []
        for h in hits:
            src = h.get("_source") or {}
            title = (src.get("title") or "").strip()
            url = (src.get("url") or "").strip()
            if not url:
                continue
            meta = src.get("meta") if isinstance(src.get("meta"), dict) else {}
            fetched_at = (src.get("fetched_at") or "") if isinstance(src.get("fetched_at"), str) else ""
            tags = []
            for k in ("tag", "tags", "path_titles"):
                v = meta.get(k) if isinstance(meta, dict) else None
                if isinstance(v, str) and v.strip():
                    tags.append(v.strip())
                elif isinstance(v, list):
                    tags.extend([str(x).strip() for x in v if str(x).strip()])
            if not any(t.lower().find("bilancio") >= 0 for t in tags):
                tags.append("Bilancio")
            item = {
                "name": title or url,
                "link": url,
                "category": "Bilanci",
                "date": _get_meta_str(meta, "last_modified") or fetched_at,
                "doc_type": _extract_doc_type(url),
                "tags": tags[:10],
            }
            items.append(item)

        return {"pa_id": pa_id, "theme": "Bilanci", "root_url": root_norm, "items": items, "total": len(items)}

    @app.get("/api/pa/{pa_id}/audit/bilanci")
    async def audit_bilanci(pa_id: str, limit: int = Query(500, ge=1, le=5000)):
        return await analysis_strategic(pa_id=pa_id, theme="Bilanci", limit=limit)

    @app.post("/api/pipeline/rag/pdf")
    async def rag_pdf(req: PDFRAGRequest):
        rag_enabled = (os.environ.get("FEATURE_RAG_ENABLED", "true") or "").strip().lower() not in {"0", "false", "no", "off"}
        if not rag_enabled:
            raise HTTPException(status_code=503, detail="Funzionalità RAG disabilitata")

        api_key = (os.environ.get("GROQ_API_KEY") or "").strip()
        if not api_key:
            raise HTTPException(status_code=503, detail="GROQ_API_KEY missing")

        if not req.files:
            raise HTTPException(status_code=400, detail="files is required")
        if len(req.files) > 15:
            raise HTTPException(status_code=400, detail="too many files (max 15)")

        question = (req.question or "").strip() or "Fornisci una sintesi strutturata (punti chiave, rischi, scadenze, valori e note operative)."
        extractor = DocumentExtractor(
            timeout_sec=int(os.environ.get("RAG_DOWNLOAD_TIMEOUT_SECONDS", "60")),
            max_bytes=int(os.environ.get("RAG_MAX_PDF_BYTES", "26214400")),
        )
        per_file_timeout = int(os.environ.get("RAG_PDF_PER_FILE_TIMEOUT_SECONDS", "120"))
        workers = int(os.environ.get("RAG_PDF_WORKERS", "2"))

        sem = asyncio.Semaphore(max(1, min(workers, 6)))
        extracted: list[tuple[str, str]] = []
        invalid: list[dict[str, str]] = []

        async def one(f: PDFRAGFile) -> None:
            link = (f.link or "").strip()
            if not link:
                invalid.append({"link": "", "reason": "empty_link"})
                return
            txt = (f.text or "").strip()
            if txt and len(txt) > 2000:
                txt = txt[:2000]
            should_fetch = (not txt) or (len(txt) < 200)  # UI spesso invia solo il titolo: troppo poco per RAG
            if should_fetch:
                async with sem:
                    try:
                        async with asyncio.timeout(per_file_timeout):
                            doc = await cached_fetch_and_extract(extractor, link)
                            txt2 = (doc.get("text") or "").strip()
                            txt = txt2
                    except Exception as e:
                        invalid.append({"link": link, "reason": "extract_failed", "detail": str(e)})
                        return
            if not txt:
                invalid.append({"link": link, "reason": "empty_text"})
                return
            extracted.append((link, txt))

        await asyncio.gather(*(one(f) for f in req.files))
        if not extracted:
            raise HTTPException(status_code=400, detail="no valid documents")

        max_chars = int(os.environ.get("RAG_MAX_CHARS", "40000"))
        total = 0
        parts: list[str] = []
        for link, txt in extracted:
            if total >= max_chars:
                break
            remain = max_chars - total
            chunk = txt[:remain]
            parts.append(f"--- Documento: {link} ---\n{chunk}\n")
            total += len(chunk)

        system_prompt = "Sei un esperto analista della Pubblica Amministrazione. Rispondi alla domanda basandoti sui documenti forniti. Usa Markdown."
        user_prompt = f"Domanda: {question}\n\nDocumenti:\n{''.join(parts)}"

        client = GroqClient.from_env(api_key)
        try:
            answer, meta = await client.chat_completion(prompt=system_prompt + "\n\n" + user_prompt, max_tokens=1200)
        except Exception as e:
            raise HTTPException(status_code=502, detail=_llm_error_msg(e))

        return {"raw_result": answer, "report": answer, "status": "success", "invalid": invalid, "meta": meta}

    @app.post("/api/rag/validate-documents")
    async def rag_validate_documents(payload: Dict[str, Any], response: Response):
        response.headers["Cache-Control"] = "no-store"
        async with httpx.AsyncClient(timeout=300.0) as client:
            r = await client.post(
                f"{_rag_service_base_url()}/v1/rag/validate-documents",
                json=payload,
                headers=_rag_service_headers(),
            )
            if r.status_code >= 400:
                detail = r.text
                if (r.headers.get("content-type") or "").startswith("application/json"):
                    try:
                        detail = (r.json() or {}).get("detail") or detail
                    except Exception:
                        pass
                raise HTTPException(status_code=r.status_code, detail=detail)
            return r.json()

    @app.post("/api/rag/sessions")
    async def rag_create_session(payload: Dict[str, Any], response: Response):
        response.headers["Cache-Control"] = "no-store"
        async with httpx.AsyncClient(timeout=300.0) as client:
            r = await client.post(
                f"{_rag_service_base_url()}/v1/rag/sessions",
                json=payload,
                headers=_rag_service_headers(),
            )
            if r.status_code >= 400:
                detail = r.text
                if (r.headers.get("content-type") or "").startswith("application/json"):
                    try:
                        detail = (r.json() or {}).get("detail") or detail
                    except Exception:
                        pass
                raise HTTPException(status_code=r.status_code, detail=detail)
            return r.json()

    @app.get("/api/rag/sessions/{session_id}/sources")
    async def rag_sources(session_id: str, response: Response):
        response.headers["Cache-Control"] = "no-store"
        async with httpx.AsyncClient(timeout=60.0) as client:
            r = await client.get(
                f"{_rag_service_base_url()}/v1/rag/sessions/{session_id}/sources",
                headers=_rag_service_headers(),
            )
            if r.status_code >= 400:
                raise HTTPException(status_code=r.status_code, detail=r.text)
            return r.json()

    @app.post("/api/rag/chat/{session_id}/stream")
    async def rag_chat_stream(session_id: str, request: Request):
        body = await request.json()
        client = httpx.AsyncClient(timeout=None)
        upstream = client.stream(
            "POST",
            f"{_rag_service_base_url()}/v1/rag/chat/{session_id}/stream",
            json=body,
            headers={**_rag_service_headers(), "Accept": "text/event-stream"},
        )
        r = await upstream.__aenter__()
        if r.status_code >= 400:
            text = await r.aread()
            await upstream.__aexit__(None, None, None)
            await client.aclose()
            raise HTTPException(status_code=r.status_code, detail=text.decode("utf-8", errors="replace"))

        async def gen():
            try:
                async for chunk in r.aiter_raw():
                    if chunk:
                        yield chunk
            finally:
                await upstream.__aexit__(None, None, None)
                await client.aclose()

        return StreamingResponse(gen(), media_type="text/event-stream")

    @app.post("/api/sync")
    async def start_sync():
        asyncio.create_task(ipa_service.check_and_sync())
        return {"status": "sync_started"}

    @app.get("/api/sync/status")
    async def get_sync_status():
        return {"status": "synced", "data_source": "ipa_opendata", "message": "Using cached IPA data"}

    @app.post("/api/analyze")
    async def analyze_document(req: AnalyzeRequest):
        api_key = (os.environ.get("GROQ_API_KEY") or "").strip()
        base_url = (os.environ.get("GROQ_API_BASE_URL") or "").strip()
        if not api_key and _is_local_llm_base_url(base_url):
            api_key = "local"
        if not api_key:
            raise HTTPException(status_code=503, detail="GROQ_API_KEY missing")

        url = (req.url or "").strip()
        extractor = DocumentExtractor(
            timeout_sec=int(os.environ.get("DOC_FETCH_TIMEOUT_SEC", "30")),
            max_bytes=int(os.environ.get("DOC_FETCH_MAX_BYTES", "2500000")),
        )
        try:
            doc = await cached_fetch_and_extract(extractor, url)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=502, detail=f"Download error: {e.response.status_code}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Extraction error: {str(e)}")

        full_text = str(doc.get("text") or "")
        rag_threshold = int(os.environ.get("RAG_TEXT_THRESHOLD", "20000"))
        use_rag = len(full_text) > rag_threshold
        mode = "direct"

        client = GroqClient.from_env(api_key)

        if use_rag:
            # === RAG MODE: document too large → chunk, embed, retrieve relevant parts ===
            mode = "rag"
            logger.info("Document too large (%d chars > %d threshold), using RAG for %s", len(full_text), rag_threshold, url)
            try:
                rag_url = (os.environ.get("RAG_SERVICE_URL") or "http://rag-service:8090").strip()
                rag_token = (os.environ.get("RAG_SERVICE_TOKEN") or "internal").strip()
                rag_headers = {"Authorization": f"Bearer {rag_token}", "Content-Type": "application/json"}

                async with httpx.AsyncClient(timeout=120) as hc:
                    # Create RAG session
                    r = await hc.post(f"{rag_url}/v1/rag/sessions", json={
                        "pa_id": "legacy-analyze",
                        "documents": [{"url": url, "title": url.split("/")[-1]}],
                    }, headers=rag_headers)
                    r.raise_for_status()
                    session = r.json()
                    session_id = session.get("session_id", "")

                    # Retrieve relevant chunks
                    r2 = await hc.post(f"{rag_url}/v1/rag/sessions/{session_id}/retrieve", json={
                        "message": "Sintesi del documento: punti chiave, contenuti principali, criticità, dati rilevanti",
                        "top_k": 12,
                    }, headers=rag_headers)
                    r2.raise_for_status()
                    chunks = r2.json().get("chunks", [])

                if chunks:
                    max_ctx = int(os.environ.get("RAG_ANALYZE_MAX_CONTEXT_CHARS", "20000"))
                    parts, total = [], 0
                    for i, ch in enumerate(chunks, start=1):
                        content = (ch.get("content") or "").strip()
                        if not content:
                            continue
                        piece = f"[{i}] {ch.get('doc_title','')}\n{content}\n\n"
                        if total + len(piece) > max_ctx:
                            break
                        parts.append(piece)
                        total += len(piece)
                    text = "".join(parts)
                    logger.info("RAG retrieved %d chunks, context=%d chars", len(chunks), len(text))
                else:
                    text = full_text[:rag_threshold]
                    mode = "rag-fallback"
            except Exception as e:
                logger.warning("RAG failed (%s), falling back to truncation", e)
                text = full_text[:rag_threshold]
                mode = "direct-fallback"
        else:
            text = full_text

        # Build prompt with (possibly RAG-filtered) text
        max_text_chars = int(os.environ.get("ANALYZE_MAX_TEXT_CHARS", "25000"))
        shrink_factor = 0.6
        max_retries_413 = 3

        result = None
        last_err = None
        meta: Dict[str, Any] = {}
        for attempt in range(max_retries_413 + 1):
            current_max = max(3000, int(max_text_chars * (shrink_factor ** attempt)))
            prompt_text = text
            if len(prompt_text) > current_max:
                prompt_text = prompt_text[:current_max] + "\n\n[... testo troncato per limiti di dimensione ...]"

            rag_note = ""
            if mode == "rag":
                rag_note = (
                    "NOTA: Il testo sottostante è composto dai passaggi più rilevanti del documento, "
                    "selezionati tramite ricerca semantica (RAG). Ogni passaggio è numerato [n].\n\n"
                )

            prompt = (
                "Sei un assistente che analizza documenti e pagine web per una Pubblica Amministrazione.\n"
                "Produci una risposta in italiano con:\n"
                "1) Sintesi (max 8 righe)\n"
                "2) Punti chiave (5-10 bullet)\n"
                "3) Eventuali criticità/assenze rilevanti (se presenti)\n\n"
                f"URL: {doc.get('url')}\n"
                f"Tipo: {doc.get('kind')} ({doc.get('content_type')})\n\n"
                f"{rag_note}"
                "Contenuto estratto (potrebbe essere parziale):\n"
                f"{prompt_text}"
            )
            try:
                result, meta = await client.chat_completion(prompt=prompt, max_tokens=1200)
                last_err = None
                break
            except httpx.HTTPStatusError as e:
                if e.response is not None and e.response.status_code == 413 and attempt < max_retries_413:
                    last_err = e
                    continue
                raise HTTPException(status_code=502, detail=_llm_error_msg(e, base_url=base_url))
            except Exception as e:
                raise HTTPException(status_code=502, detail=_llm_error_msg(e, base_url=base_url))

        if result is None:
            detail = _llm_error_msg(last_err, base_url=base_url) if last_err else "empty_response"
            raise HTTPException(status_code=502, detail=detail)

        return {"result": result, "url": doc.get("url") or url, "kind": doc.get("kind"), "mode": mode, "meta": meta}

    @app.post("/api/bilanci/analysis/dataset")
    async def bilanci_analysis_dataset(req: BilancioDatasetRequest, response: Response):
        response.headers["Cache-Control"] = "no-store"
        api_key = (os.environ.get("GROQ_API_KEY") or "").strip()
        base_url = (os.environ.get("GROQ_API_BASE_URL") or "").strip()

        url = _normalize_http_url(req.url or "")
        if not url:
            raise HTTPException(status_code=400, detail="missing_url")

        extractor = DocumentExtractor(
            timeout_sec=int(os.environ.get("BILANCIO_DOWNLOAD_TIMEOUT_SECONDS", os.environ.get("RAG_DOWNLOAD_TIMEOUT_SECONDS", "60"))),
            max_bytes=int(os.environ.get("BILANCIO_MAX_PDF_BYTES", os.environ.get("RAG_MAX_PDF_BYTES", "26214400"))),
        )
        try:
            doc = await cached_fetch_and_extract(extractor, url)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        except httpx.HTTPStatusError as e:
            raise HTTPException(status_code=502, detail=f"Download error: {e.response.status_code}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Extraction error: {str(e)}")

        if (doc.get("kind") or "") != "pdf":
            raise HTTPException(status_code=400, detail="only_pdf_supported")

        text = str(doc.get("text") or "").strip()
        if not text:
            raise HTTPException(status_code=400, detail="empty_text")

        try:
            m_year = re.search(r"\b(20\d{2}|19\d{2})\b", text[:2000])
            year = m_year.group(1) if m_year else ""
        except Exception:
            year = ""
        year = year or datetime.now(timezone.utc).strftime("%Y")

        totals = _extract_totals(text)
        parsed = _build_bilancio_dataset_from_totals(
            totals=totals,
            url=str(doc.get("url") or url),
            title=(req.title or "").strip(),
            pa_id=(req.pa_id or "").strip(),
            year=year,
        )
        if parsed is not None:
            return {"status": "success", "dataset": parsed, "meta": {"mode": "deterministic"}}

        if not api_key and _is_local_llm_base_url(base_url):
            api_key = "local"
        if not api_key:
            raise HTTPException(status_code=503, detail="GROQ_API_KEY missing")

        max_chars = int(os.environ.get("BILANCIO_MAX_CHARS", "140000"))
        if len(text) > max_chars:
            text = text[:max_chars]
        llm_max_chars = int(os.environ.get("BILANCIO_LLM_MAX_CHARS", "20000"))

        client = GroqClient.from_env(api_key)
        retries_413 = int(os.environ.get("BILANCIO_GROQ_413_RETRIES", "3"))
        retries_413 = max(0, min(6, retries_413))
        shrink = float(os.environ.get("BILANCIO_GROQ_413_SHRINK", "0.65"))
        shrink = max(0.2, min(0.9, shrink))
        answer = None
        meta: Dict[str, Any] = {}
        last_413 = None
        for attempt in range(retries_413 + 1):
            factor = shrink**attempt
            ctx = _select_bilancio_context(text, max_chars=max(2000, int(llm_max_chars * factor)))
            prompt = _bilancio_dataset_prompt(
                url=str(doc.get("url") or url),
                title=(req.title or "").strip(),
                pa_id=(req.pa_id or "").strip(),
                text=ctx,
            )
            try:
                answer, meta = await client.chat_completion(prompt=prompt, max_tokens=2000)
                last_413 = None
                break
            except httpx.HTTPStatusError as e:
                if e.response is not None and e.response.status_code == 413:
                    last_413 = e
                    continue
                raise HTTPException(status_code=502, detail=_llm_error_msg(e, base_url=base_url))
            except Exception as e:
                raise HTTPException(status_code=502, detail=_llm_error_msg(e, base_url=base_url))
        if answer is None and last_413 is not None:
            raise HTTPException(status_code=413, detail="llm_payload_too_large")

        assert isinstance(answer, str)
        try:
            dataset = _extract_json_from_llm(answer)
        except Exception:
            return {
                "status": "partial",
                "raw_result": answer,
                "error": "llm_invalid_json",
                "meta": {**(meta or {}), "mode": "llm_raw"},
            }

        dataset = _sanitize_bilancio_dataset(
            dataset,
            url=str(doc.get("url") or url),
            title=(req.title or "").strip(),
            pa_id=(req.pa_id or "").strip(),
        )

        charts = dataset.get("charts") if isinstance(dataset, dict) else None
        if not isinstance(charts, dict):
            raise HTTPException(status_code=502, detail="invalid_dataset_shape")

        required = {
            "spesa_macro_common_size",
            "entrate_macro_common_size",
            "corrente_vs_capitale_common_size",
            "personale_quote",
            "rigidita_spesa",
            "saldo_corrente",
            "onere_finanziario",
            "kpi_heatmap",
        }
        missing = sorted([k for k in required if k not in charts])
        if missing:
            return {
                "status": "partial",
                "dataset": dataset,
                "error": "dataset_missing_charts",
                "missing_charts": missing,
                "meta": {**(meta or {}), "mode": "llm_partial"},
            }

        return {"status": "success", "dataset": dataset, "meta": meta}

    class PublishingFile(BaseModel):
        url: str
        title: str = ""

    class PublishingEvaluateRequest(BaseModel):
        branch_hint: str = ""
        files: List[PublishingFile]

    class PublishingExtractRequest(BaseModel):
        url: str
        title: str = ""
        branch_hint: str = ""
        schema_id: str = ""
        pa_id: str = ""

    def _schema_keywords(schema: dict) -> set[str]:
        out: set[str] = set()
        title = schema.get("title")
        if isinstance(title, str):
            for w in re.findall(r"[a-zA-ZÀ-ÿ0-9]{3,}", title.lower()):
                out.add(w)
        def walk(obj: Any, depth: int) -> None:
            if depth > 4:
                return
            if isinstance(obj, dict):
                props = obj.get("properties")
                if isinstance(props, dict):
                    for k, v in list(props.items())[:80]:
                        if isinstance(k, str) and len(k) >= 3:
                            out.add(k.lower())
                        walk(v, depth + 1)
                defs = obj.get("$defs") if isinstance(obj.get("$defs"), dict) else obj.get("definitions")
                if isinstance(defs, dict):
                    for v in list(defs.values())[:40]:
                        walk(v, depth + 1)
            elif isinstance(obj, list):
                for v in obj[:40]:
                    walk(v, depth + 1)
        walk(schema, 0)
        return out

    def _compat_score(*, schema_key: str, schema_title: str, branch_hint: str, url: str, title: str, text: str, keywords: set[str]) -> int:
        combo = " ".join([branch_hint or "", url or "", title or ""]).lower()
        score = 0
        sk = (schema_key or "").strip().lower()
        if sk:
            if sk in combo:
                score += 55
            else:
                m = re.match(r"^art(\d+)(?:-bis)?$", sk)
                if m:
                    num = m.group(1)
                    if re.search(rf"\bart\.?\s*{re.escape(num)}\b", combo):
                        score += 55
                if sk == "art4-bis" and re.search(r"\bart\.?\s*4\s*[- ]?\s*bis\b", combo):
                    score += 55
        if text:
            t = text.lower()
            hits = 0
            for kw in list(keywords)[:300]:
                if kw and kw in t:
                    hits += 1
            if hits > 0:
                score += 40 + min(45, hits * 10)
        if schema_title and schema_title.lower() in combo:
            score += 10
        return min(100, max(0, int(score)))

    publishing_eval_cache: dict[str, tuple[float, Any]] = {}

    def _cache_get(key: str, ttl_sec: int) -> Any:
        item = publishing_eval_cache.get(key)
        if not item:
            return None
        ts, val = item
        if (asyncio.get_event_loop().time() - ts) > ttl_sec:
            publishing_eval_cache.pop(key, None)
            return None
        return val

    def _cache_set(key: str, val: Any) -> None:
        publishing_eval_cache[key] = (asyncio.get_event_loop().time(), val)

    def _resolve_schema_ref(schema_root: dict, node: Any) -> dict:
        """Resolve a single $ref in a JSON Schema node, returning the merged definition."""
        if not isinstance(node, dict):
            return node if isinstance(node, dict) else {}
        ref = node.get("$ref", "")
        if ref and isinstance(ref, str) and ref.startswith("#/definitions/"):
            def_name = ref.split("/")[-1]
            resolved = (schema_root.get("definitions") or {}).get(def_name, {})
            if isinstance(resolved, dict):
                merged = dict(resolved)
                for k, v in node.items():
                    if k != "$ref":
                        merged.setdefault(k, v)
                return merged
        return node

    def _compute_completeness_score(
        schema_obj: dict, data_obj: Any, *, _depth: int = 0, _seen: set | None = None
    ) -> dict[str, Any]:
        """Walk schema + data in parallel, counting leaf fields and how many are populated.

        Returns ``{"filled": N, "total": M, "pct": round(N/M*100)}``.
        A leaf field is any schema property whose resolved type is NOT 'object'
        (strings, numbers, booleans, arrays count as leaves).
        For arrays, the array itself is the leaf; items inside are not double-counted.
        oneOf / anyOf: the function picks the variant that maximises filled count.
        """
        if _seen is None:
            _seen = set()
        if _depth > 12:
            return {"filled": 0, "total": 0, "pct": 0}

        def _is_filled(value: Any) -> bool:
            if value is None:
                return False
            if isinstance(value, str):
                return len(value.strip()) > 0
            if isinstance(value, list):
                return len(value) > 0
            if isinstance(value, dict):
                return len(value) > 0
            return True  # numbers, booleans

        resolved = _resolve_schema_ref(schema_obj, schema_obj if _depth == 0 else {})

        def _walk(node_schema: dict, node_data: Any, depth: int) -> tuple[int, int]:
            node_schema = _resolve_schema_ref(schema_obj, node_schema)
            node_id = id(node_schema)
            if node_id in _seen:
                return 0, 0
            _seen.add(node_id)
            try:
                typ = node_schema.get("type", "")
                props = node_schema.get("properties")

                # --- Handle oneOf / anyOf at this level ---
                for combo_key in ("oneOf", "anyOf"):
                    variants = node_schema.get(combo_key)
                    if isinstance(variants, list) and variants:
                        best_filled, best_total = 0, 0
                        for variant in variants:
                            vr = _resolve_schema_ref(schema_obj, variant) if isinstance(variant, dict) else {}
                            vprops = vr.get("properties")
                            if isinstance(vprops, dict):
                                # Merge parent props with variant props
                                merged_schema = dict(node_schema)
                                merged_schema.pop(combo_key, None)
                                merged_props = dict(props) if isinstance(props, dict) else {}
                                merged_props.update(vprops)
                                merged_schema["properties"] = merged_props
                                f, t = _walk(merged_schema, node_data, depth)
                                if t > best_total or (t == best_total and f > best_filled):
                                    best_filled, best_total = f, t
                            else:
                                # Variant with only "required" constraint (v2-style)
                                req = vr.get("required", [])
                                if isinstance(req, list) and req and isinstance(props, dict):
                                    f, t = 0, 0
                                    for rk in req:
                                        if rk in (props or {}):
                                            cf, ct = _walk(
                                                _resolve_schema_ref(schema_obj, props[rk]),
                                                node_data.get(rk) if isinstance(node_data, dict) else None,
                                                depth + 1,
                                            )
                                            f += cf
                                            t += ct
                                    if t > best_total or (t == best_total and f > best_filled):
                                        best_filled, best_total = f, t
                        if best_total > 0:
                            # Collect all variant-required keys to exclude non-selected variants
                            all_variant_keys: set[str] = set()
                            best_variant_keys: set[str] = set()
                            best_variant_idx = -1
                            for vi, variant in enumerate(variants):
                                vr = _resolve_schema_ref(schema_obj, variant) if isinstance(variant, dict) else {}
                                vreq = vr.get("required", [])
                                if isinstance(vreq, list):
                                    for rk in vreq:
                                        all_variant_keys.add(rk)
                            # Find which variant was the best (re-check)
                            for vi, variant in enumerate(variants):
                                vr = _resolve_schema_ref(schema_obj, variant) if isinstance(variant, dict) else {}
                                vreq = vr.get("required", [])
                                if isinstance(vreq, list) and vreq:
                                    f, t = 0, 0
                                    for rk in vreq:
                                        if rk in (props or {}):
                                            cf, ct = _walk(
                                                _resolve_schema_ref(schema_obj, props[rk]),
                                                node_data.get(rk) if isinstance(node_data, dict) else None,
                                                depth + 1,
                                            )
                                            f += cf
                                            t += ct
                                    if t == best_total and f == best_filled:
                                        best_variant_keys = set(vreq)
                                        break
                            # Also count non-variant parent props (excluding non-selected variant keys)
                            excluded_keys = all_variant_keys - best_variant_keys
                            extra_f, extra_t = 0, 0
                            if isinstance(props, dict):
                                for pk, pv in props.items():
                                    if pk in excluded_keys:
                                        continue  # Skip non-selected variant keys
                                    pv_r = _resolve_schema_ref(schema_obj, pv) if isinstance(pv, dict) else pv
                                    pt = pv_r.get("type", "") if isinstance(pv_r, dict) else ""
                                    if pt == "object" or (isinstance(pv_r, dict) and pv_r.get("properties")):
                                        cf, ct = _walk(pv_r, node_data.get(pk) if isinstance(node_data, dict) else None, depth + 1)
                                        extra_f += cf
                                        extra_t += ct
                                    else:
                                        extra_t += 1
                                        if isinstance(node_data, dict) and _is_filled(node_data.get(pk)):
                                            extra_f += 1
                            return best_filled + extra_f, best_total + extra_t

                if isinstance(props, dict) and (typ == "object" or typ == ""):
                    filled_count, total_count = 0, 0
                    for prop_name, prop_schema in props.items():
                        pr = _resolve_schema_ref(schema_obj, prop_schema) if isinstance(prop_schema, dict) else {}
                        pt = pr.get("type", "") if isinstance(pr, dict) else ""
                        child_data = node_data.get(prop_name) if isinstance(node_data, dict) else None
                        if pt == "object" or (isinstance(pr, dict) and pr.get("properties")):
                            cf, ct = _walk(pr, child_data, depth + 1)
                            filled_count += cf
                            total_count += ct
                        else:
                            # Leaf field (string, number, boolean, array)
                            total_count += 1
                            if _is_filled(child_data):
                                filled_count += 1
                    return filled_count, total_count

                # Leaf node (non-object, e.g. called directly)
                return (1 if _is_filled(node_data) else 0), 1
            finally:
                _seen.discard(node_id)

        filled, total = _walk(resolved, data_obj, 0)
        pct = round(filled / total * 100) if total > 0 else 0
        return {"filled": filled, "total": total, "pct": pct}

    def _schema_allows_path(schema_obj: Any, path: list[str]) -> bool:
        if not isinstance(schema_obj, dict):
            return False
        cur = schema_obj
        for k in path:
            cur = _resolve_schema_ref(schema_obj, cur)
            if not isinstance(cur, dict):
                return False
            props = cur.get("properties")
            if not isinstance(props, dict) or k not in props:
                return False
            cur = props[k]
        return True

    def _ensure_path_dict(obj: dict, path: list[str]) -> dict:
        cur: dict = obj
        for k in path:
            nxt = cur.get(k)
            if not isinstance(nxt, dict):
                nxt = {}
                cur[k] = nxt
            cur = nxt
        return cur

    def _sanitize_nulls_deep(data: Any, schema_node: Any, schema_root: dict) -> Any:
        """Recursively replace *null* values with type-appropriate defaults.

        Walks the data structure in parallel with the JSON Schema.  For every
        ``null`` value the function checks the declared type and substitutes:
        string → "", array → [], object → {}, number/integer → 0, boolean → False.
        This prevents trivial 'None is not of type …' validation errors.
        """
        resolved = _resolve_schema_ref(schema_root, schema_node) if isinstance(schema_node, dict) else {}
        if not isinstance(resolved, dict):
            resolved = {}

        if data is None:
            st = resolved.get("type", "")
            if st == "string":
                return ""
            if st == "array":
                return []
            if st == "object":
                return {}
            if st in ("number", "integer"):
                return 0
            if st == "boolean":
                return False
            return data   # unknown type – leave as null

        if isinstance(data, dict):
            props = resolved.get("properties") or {}
            for key in list(data.keys()):
                if key in props:
                    data[key] = _sanitize_nulls_deep(data[key], props[key], schema_root)
            # Also try oneOf variants so nested null fields get resolved
            for variant in (resolved.get("oneOf") or []):
                vr = _resolve_schema_ref(schema_root, variant) if isinstance(variant, dict) else {}
                vprops = vr.get("properties") or {} if isinstance(vr, dict) else {}
                for key in list(data.keys()):
                    if key in vprops and data[key] is None:
                        data[key] = _sanitize_nulls_deep(None, vprops[key], schema_root)

        if isinstance(data, list):
            items_def = resolved.get("items")
            if isinstance(items_def, dict):
                for i in range(len(data)):
                    data[i] = _sanitize_nulls_deep(data[i], items_def, schema_root)
            elif isinstance(items_def, list):
                for i in range(min(len(data), len(items_def))):
                    data[i] = _sanitize_nulls_deep(data[i], items_def[i], schema_root)

        return data

    def _strip_additional_properties(data: Any, schema_node: Any, schema_root: dict) -> Any:
        """Recursively remove properties not declared in the schema when additionalProperties is false.

        This prevents validation failures caused by the LLM hallucinating field names
        that don't exist in the schema.
        """
        resolved = _resolve_schema_ref(schema_root, schema_node) if isinstance(schema_node, dict) else {}
        if not isinstance(resolved, dict):
            return data

        if isinstance(data, dict):
            props = resolved.get("properties") or {}
            additional = resolved.get("additionalProperties", True)

            # For oneOf/anyOf, collect all possible property names from all variants
            extra_props: set[str] = set()
            for kw in ("oneOf", "anyOf"):
                for variant in (resolved.get(kw) or []):
                    vr = _resolve_schema_ref(schema_root, variant) if isinstance(variant, dict) else {}
                    if isinstance(vr, dict) and isinstance(vr.get("properties"), dict):
                        extra_props.update(vr["properties"].keys())

            allowed_keys = set(props.keys()) | extra_props
            if additional is False and allowed_keys:
                for key in list(data.keys()):
                    if key not in allowed_keys:
                        del data[key]

            # Recurse into declared properties
            for key in list(data.keys()):
                if key in props:
                    data[key] = _strip_additional_properties(data[key], props[key], schema_root)
                else:
                    # Try to find the key in oneOf/anyOf variants
                    for kw in ("oneOf", "anyOf"):
                        for variant in (resolved.get(kw) or []):
                            vr = _resolve_schema_ref(schema_root, variant) if isinstance(variant, dict) else {}
                            vprops = vr.get("properties") if isinstance(vr, dict) else None
                            if isinstance(vprops, dict) and key in vprops:
                                data[key] = _strip_additional_properties(data[key], vprops[key], schema_root)
                                break

        if isinstance(data, list):
            items_def = resolved.get("items")
            if isinstance(items_def, dict):
                for i in range(len(data)):
                    data[i] = _strip_additional_properties(data[i], items_def, schema_root)

        return data

    def _map_ambito_soggettivo(schema_obj: Any, ipa_value: str, *, path_key: str = "ambitoSoggettivo") -> str:
        """Map IPA admin type to the enum value expected by the schema.

        art13-v1.0.0 uses short enum: Si / Parzialmente / No
        art31, art4-bis, art13-v2.0.0 use long enum: Soggetto tenuto all'obbligo...
        This function detects which enum the schema expects and returns the correct value.
        """
        v = (ipa_value or "").strip()
        if not v:
            return v
        # Resolve the enum from the schema definition
        allowed: list[str] = []
        try:
            props = schema_obj.get("properties", {})
            intest = props.get("intestazione", {})
            # Follow $ref if present
            ref = intest.get("$ref", "")
            if ref and ref.startswith("#/definitions/"):
                def_name = ref.split("/")[-1]
                intest = schema_obj.get("definitions", {}).get(def_name, {})
            amm_props = intest.get("properties", {}).get("amministrazione", {})
            ref2 = amm_props.get("$ref", "")
            if ref2 and ref2.startswith("#/definitions/"):
                def_name2 = ref2.split("/")[-1]
                amm_props = schema_obj.get("definitions", {}).get(def_name2, {})
            field_def = amm_props.get("properties", {}).get(path_key, {})
            ref3 = field_def.get("$ref", "")
            if ref3 and ref3.startswith("#/definitions/"):
                def_name3 = ref3.split("/")[-1]
                field_def = schema_obj.get("definitions", {}).get(def_name3, {})
            allowed = field_def.get("enum", [])
        except Exception:
            allowed = []

        if not allowed:
            return v

        # If the value is already in the enum, use it as-is
        if v in allowed:
            return v

        # Short enum mapping (Si / Parzialmente / No)
        short_map = {
            "si": "Si", "parzialmente": "Parzialmente", "no": "No",
        }
        # Long enum mapping
        long_map = {
            "soggetto tenuto all'obbligo di pubblicazione": "si",
            "soggetto tenuto parzialmente all'obbligo di pubblicazione": "parzialmente",
            "soggetto non tenuto all'obbligo di pubblicazione": "no",
        }
        vl = v.lower()
        # Long → short
        if vl in long_map:
            short_val = short_map.get(long_map[vl], "")
            if short_val and short_val in allowed:
                return short_val
        # Short → long
        if vl in short_map:
            for long_val, short_key in long_map.items():
                if short_key == vl:
                    for a in allowed:
                        if a.lower() == long_val:
                            return a
        # Fallback: return first enum value as safe default
        return allowed[0] if allowed else v

    def _apply_prefill_in_place(*, schema_obj: Any, data_obj: Any, admin: Any, today_ddmmyyyy: str) -> None:
        if not isinstance(data_obj, dict):
            return
        if _schema_allows_path(schema_obj, ["intestazione", "dataPubblicazione"]):
            intest = _ensure_path_dict(data_obj, ["intestazione"])
            if not str(intest.get("dataPubblicazione") or "").strip():
                intest["dataPubblicazione"] = today_ddmmyyyy
        if _schema_allows_path(schema_obj, ["intestazione", "dataUltimaModifica"]):
            intest = _ensure_path_dict(data_obj, ["intestazione"])
            if not str(intest.get("dataUltimaModifica") or "").strip():
                intest["dataUltimaModifica"] = today_ddmmyyyy
        if admin:
            amm_cf = str(getattr(admin, "cf", "") or "").strip()
            amm_name = str(getattr(admin, "name", "") or "").strip()
            amm_type = str(getattr(admin, "type", "") or "").strip()
            if amm_name and _schema_allows_path(schema_obj, ["intestazione", "amministrazione", "denominazione"]):
                amm = _ensure_path_dict(data_obj, ["intestazione", "amministrazione"])
                if not str(amm.get("denominazione") or "").strip():
                    amm["denominazione"] = amm_name
            if amm_cf and re.fullmatch(r"\d{11}", amm_cf) and _schema_allows_path(schema_obj, ["intestazione", "amministrazione", "codiceFiscale"]):
                amm = _ensure_path_dict(data_obj, ["intestazione", "amministrazione"])
                if not str(amm.get("codiceFiscale") or "").strip():
                    amm["codiceFiscale"] = amm_cf
            if amm_type and _schema_allows_path(schema_obj, ["intestazione", "amministrazione", "ambitoSoggettivo"]):
                amm = _ensure_path_dict(data_obj, ["intestazione", "amministrazione"])
                if not str(amm.get("ambitoSoggettivo") or "").strip():
                    amm["ambitoSoggettivo"] = _map_ambito_soggettivo(schema_obj, amm_type)
            # Try 'ambito' path as well (art31, art4-bis use this name)
            if amm_type and _schema_allows_path(schema_obj, ["intestazione", "amministrazione", "ambito"]):
                amm = _ensure_path_dict(data_obj, ["intestazione", "amministrazione"])
                if not str(amm.get("ambito") or "").strip():
                    amm["ambito"] = _map_ambito_soggettivo(schema_obj, amm_type, path_key="ambito")

    def _apply_anno_prefill(data_obj: Any, schema_obj: Any, title: str, url: str) -> None:
        """Extract year from title/URL and fill annoDiRiferimento.

        Title year always takes priority over LLM-guessed year because the
        document title usually contains the correct reference period.
        """
        if not isinstance(data_obj, dict):
            return
        if not _schema_allows_path(schema_obj, ["intestazione", "annoDiRiferimento"]):
            return
        # Extract years from title first (higher priority), then URL
        title_years = re.findall(r'\b((?:19|20)\d{2})\b', title or "")
        url_years = re.findall(r'\b((?:19|20)\d{2})\b', url or "")
        # Prefer title year; if multiple, take the first one
        best_year: int | None = None
        for y_str in title_years:
            y = int(y_str)
            if 1990 <= y <= 2099:
                best_year = y
                break
        if best_year is None:
            for y_str in url_years:
                y = int(y_str)
                if 1990 <= y <= 2099:
                    best_year = y
                    break
        if best_year is not None:
            intest = _ensure_path_dict(data_obj, ["intestazione"])
            intest["annoDiRiferimento"] = best_year

    def _apply_variant_prefill(data_obj: Any, schema_obj: Any, admin: Any, url: str,
                                text: str = "", branch_hint: str = "") -> None:
        """Fill empty variant-specific fields with sensible defaults.

        - organigramma: always set to document URL if empty
        - organizzazione: fill first entry from admin data if empty
        """
        if not isinstance(data_obj, dict) or not isinstance(schema_obj, dict):
            return
        variant_hint = _select_oneof_variant_hint(schema_obj, admin, text, branch_hint)
        if not variant_hint:
            return
        target_key = variant_hint.split()[0].strip()
        props = schema_obj.get("properties", {})
        if target_key not in props:
            return
        target_props = props[target_key].get("properties", {})
        target_data = data_obj.get(target_key)
        if not isinstance(target_data, dict):
            target_data = {}
            data_obj[target_key] = target_data

        # Ensure organigramma = URL
        if "organigramma" in target_props:
            cur = str(target_data.get("organigramma") or "").strip()
            if not cur or not cur.startswith("http"):
                target_data["organigramma"] = url if url else ""

        # Ensure organizzazione has at least one meaningful entry
        if "organizzazione" in target_props and admin:
            org_arr = target_data.get("organizzazione")
            if not isinstance(org_arr, list) or len(org_arr) == 0:
                org_arr = [{}]
                target_data["organizzazione"] = org_arr
            first_org = org_arr[0] if org_arr else {}
            if not isinstance(first_org, dict):
                first_org = {}
                org_arr[0] = first_org
            admin_name = str(getattr(admin, "name", "") or "").strip()
            if admin_name and not str(first_org.get("denominazione") or "").strip():
                first_org["denominazione"] = admin_name

    # -- Type-mismatch repair (e.g. object where string expected) ------
    def _repair_type_mismatches(data_obj: Any, schema_obj: Any, *, url: str = "",
                                admin: Any = None, text: str = "", branch_hint: str = "") -> None:
        """Fix common LLM mistakes where data type doesn't match schema type.

        Cross-variant-aware: when organigramma is an object in any variant, moves
        org data to the CORRECT variant's organizzazione (determined by hint).
        """
        if not isinstance(data_obj, dict) or not isinstance(schema_obj, dict):
            return
        props = schema_obj.get("properties", {})

        # Determine correct target variant (e.g. "schemaPubblicheAmministrazioni")
        variant_hint = _select_oneof_variant_hint(schema_obj, admin, text, branch_hint)
        target_key = variant_hint.split()[0].strip() if variant_hint else ""
        target_props = props.get(target_key, {}).get("properties", {}) if target_key else {}
        target_has_organizzazione = ("organizzazione" in target_props)

        # Collect misplaced org objects from any variant's string fields
        collected_org_objects: list[dict] = []

        for key, prop_schema in props.items():
            if key == "intestazione":
                continue
            if not isinstance(prop_schema, dict):
                continue
            variant_data = data_obj.get(key)
            if not isinstance(variant_data, dict):
                continue
            variant_props = prop_schema.get("properties", {})
            for sub_key, sub_schema in variant_props.items():
                resolved = _resolve_schema_ref(schema_obj, sub_schema) if isinstance(sub_schema, dict) else sub_schema
                expected_type = resolved.get("type", "") if isinstance(resolved, dict) else ""
                actual_value = variant_data.get(sub_key)
                if expected_type == "string" and isinstance(actual_value, dict):
                    org_keys = {"denominazione", "competenze", "contatti", "uffici"}
                    if org_keys & set(actual_value.keys()):
                        collected_org_objects.append(actual_value)
                        logger.info("Collected misplaced org data from %s.%s", key, sub_key)
                    variant_data[sub_key] = url if url else ""
                elif expected_type == "string" and isinstance(actual_value, list):
                    if actual_value and isinstance(actual_value[0], str):
                        variant_data[sub_key] = actual_value[0]
                    else:
                        variant_data[sub_key] = url if url else ""

        # Place collected org objects into correct variant's organizzazione
        if collected_org_objects and target_has_organizzazione and target_key:
            target_data = _ensure_path_dict(data_obj, [target_key])
            org_arr = target_data.get("organizzazione")
            if not isinstance(org_arr, list):
                org_arr = []
            for org_obj in collected_org_objects:
                org_arr.append(org_obj)
            target_data["organizzazione"] = org_arr
            logger.info("Placed %d org objects into %s.organizzazione", len(collected_org_objects), target_key)

    # -- Date format normaliser (ISO → DD/MM/YYYY) ------
    _ISO_DATE_RE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")

    def _fix_date_formats_deep(data_obj: Any) -> None:
        """Walk data and convert ISO dates (YYYY-MM-DD) to DD/MM/YYYY."""
        if isinstance(data_obj, dict):
            for k, v in data_obj.items():
                if isinstance(v, str):
                    m = _ISO_DATE_RE.match(v.strip())
                    if m:
                        data_obj[k] = f"{m.group(3)}/{m.group(2)}/{m.group(1)}"
                elif isinstance(v, (dict, list)):
                    _fix_date_formats_deep(v)
        elif isinstance(data_obj, list):
            for item in data_obj:
                _fix_date_formats_deep(item)

    # -- Variant data migration (move data from wrong variant to correct one) ------
    def _migrate_variant_data(data_obj: Any, schema_obj: Any, admin: Any, text: str, branch_hint: str) -> None:
        """If the LLM filled the wrong oneOf variant, migrate data to the correct one
        and always clear wrong variant keys to satisfy oneOf constraint.

        For art13: all three variant keys share some sub-property names (e.g. organigramma,
        organizzazione). If the targeted variant is empty but another has data, copy it over.
        Wrong variant keys are always emptied regardless.
        """
        if not isinstance(data_obj, dict) or not isinstance(schema_obj, dict):
            return
        variant_hint = _select_oneof_variant_hint(schema_obj, admin, text, branch_hint)
        if not variant_hint:
            return
        # Extract the actual variant key from the hint string (first word)
        target_key = variant_hint.split()[0].strip()
        if target_key not in schema_obj.get("properties", {}):
            return
        # Identify all other variant keys
        all_variant_keys = [
            k for k in schema_obj.get("properties", {}).keys()
            if k != "intestazione" and k != target_key
        ]
        # Get target variant data
        target_data = data_obj.get(target_key)
        target_has_data = isinstance(target_data, dict) and any(
            _is_filled_value(v) for v in target_data.values()
        )
        # If target is empty, try migrating from wrong variants
        if not target_has_data:
            best_source_key = ""
            best_filled = 0
            for vk in all_variant_keys:
                vdata = data_obj.get(vk)
                if isinstance(vdata, dict):
                    cnt = sum(1 for v in vdata.values() if _is_filled_value(v))
                    if cnt > best_filled:
                        best_filled = cnt
                        best_source_key = vk
            if best_source_key and best_filled > 0:
                source_data = data_obj[best_source_key]
                target_schema_props = schema_obj.get("properties", {}).get(target_key, {}).get("properties", {})
                if target_schema_props:
                    new_target: dict = {}
                    for prop_name, prop_schema in target_schema_props.items():
                        if prop_name in source_data and _is_filled_value(source_data[prop_name]):
                            new_target[prop_name] = source_data[prop_name]
                        elif isinstance(target_data, dict) and prop_name in target_data:
                            new_target[prop_name] = target_data[prop_name]
                    if new_target:
                        data_obj[target_key] = new_target
                        logger.info("Migrated variant data from %s to %s (%d fields)", best_source_key, target_key, len(new_target))
        # ALWAYS remove wrong variant keys entirely to satisfy oneOf constraint
        for vk in all_variant_keys:
            if vk in data_obj:
                del data_obj[vk]
                logger.info("Removed wrong variant key %s", vk)

    def _is_filled_value(v: Any) -> bool:
        if v is None:
            return False
        if isinstance(v, str):
            return len(v.strip()) > 0
        if isinstance(v, list):
            return len(v) > 0
        if isinstance(v, dict):
            return any(_is_filled_value(vv) for vv in v.values())
        return True

    def _select_oneof_variant_hint(schema_obj: Any, admin: Any, text: str, branch_hint: str) -> str:
        """Pre-classify which oneOf variant should be used based on admin type and text content.

        Returns a human-readable hint string for the LLM, or empty string if not determinable.
        """
        if not isinstance(schema_obj, dict):
            return ""
        schema_id = str(schema_obj.get("$id") or "").lower()
        title = str(schema_obj.get("title") or "").lower()
        admin_type = str(getattr(admin, "type", "") or "").lower() if admin else ""
        combo = (branch_hint or "").lower() + " " + (text or "")[:2000].lower()

        # art13: PA / Ordini professionali / Società ed enti
        if "art13" in schema_id or "art. 13" in title:
            if "ordine" in admin_type or "collegio" in admin_type or "ordine" in combo or "collegio" in combo:
                return "schemaOrdiniCollegiProf (Ordini e collegi professionali)"
            if any(k in admin_type for k in ["societa", "società", "ente privato", "ente pubblico economico"]):
                return "schemaSocietaEdEnti (Società in controllo pubblico / Enti)"
            if any(k in combo for k in ["società", "societa", "ente pubblico economico", "ente privato"]):
                return "schemaSocietaEdEnti (Società in controllo pubblico / Enti)"
            # Default for PA
            return "schemaPubblicheAmministrazioni (Pubbliche amministrazioni)"

        # art31: OIV / Organismo analogo / Organi di revisione / Organi di controllo
        if "art31" in schema_id or "art. 31" in title:
            if "oiv" in combo or "organo indipendente di valutazione" in combo:
                return "attiOrganoIndipendenteDiValidazione (OIV)"
            if "organismo" in combo and ("valutazione" in combo or "analogo" in combo):
                return "attiOrganismiDiValutazioneAnaloghi (Organismi di valutazione analoghi)"
            if "corte dei conti" in combo or "organi di controllo" in combo:
                return "attiOrganiDiControllo (Organi di controllo - Corte dei Conti)"
            if "revisione" in combo or "revisori" in combo:
                return "attiOrganiDiRevisione (Organi di revisione)"
            return ""

        return ""

    def _load_fewshot_example(schema_obj: Any) -> str:
        """Load a few-shot example JSON file matching the schema, if available.

        Looks in the schemas directory for an 'Es. JSON' subfolder or similar.
        Returns a formatted prompt block, or empty string.
        """
        if not isinstance(schema_obj, dict):
            return ""
        root = _publishing_schemas_root()
        schema_id = str(schema_obj.get("$id") or "").lower()
        schema_key = ""
        if "art13" in schema_id:
            schema_key = "art13"
        elif "art31" in schema_id:
            schema_key = "art31"
        elif "art4-bis" in schema_id or "art4bis" in schema_id:
            schema_key = "art4-bis"
        if not schema_key:
            # Try from title
            t = str(schema_obj.get("title") or "").lower()
            if "art. 13" in t or "art.13" in t:
                schema_key = "art13"
            elif "art. 31" in t or "art.31" in t:
                schema_key = "art31"
            elif "art. 4" in t and "bis" in t:
                schema_key = "art4-bis"
        if not schema_key:
            return ""

        # Search for example files
        example_dirs = ["Es. JSON", "examples", "esempi"]
        for edir in example_dirs:
            for dirpath in [root, root / "JSON"]:
                ed = dirpath / edir
                if ed.is_dir():
                    for f in sorted(ed.iterdir()):
                        if f.is_file() and f.suffix.lower() == ".json" and schema_key.replace("-", "") in f.name.lower().replace("-", "").replace("_", ""):
                            try:
                                example_text = f.read_text(encoding="utf-8")
                                example_obj = json.loads(example_text)
                                # Truncate if very large
                                compact = json.dumps(example_obj, ensure_ascii=False, indent=2)
                                if len(compact) > 4000:
                                    compact = compact[:4000] + "\n... (troncato)"
                                return (
                                    "Esempio di output JSON valido per questo schema (usa come riferimento strutturale, NON copiare i dati):\n"
                                    f"{compact}\n\n"
                                )
                            except Exception:
                                continue
        return ""

    async def _llm_json_with_repair(
        *,
        client: GroqClient,
        schema_obj: Any,
        extracted_text: str,
        branch_hint: str,
        url: str,
        title: str,
        admin: Any,
    ) -> tuple[dict, dict]:
        max_attempts = max(0, int(os.environ.get("PUBLISHING_LLM_REPAIR_ATTEMPTS", "3")))
        today = datetime.now().strftime("%d/%m/%Y")
        # Build explicit list of allowed top-level properties from the schema
        _allowed_top = ", ".join(sorted(schema_obj.get("properties", {}).keys())) if isinstance(schema_obj, dict) and isinstance(schema_obj.get("properties"), dict) else ""
        base_rules = (
            "Regole STRICT:\n"
            "- Restituisci SOLO JSON (nessun Markdown, nessun testo).\n"
            "- Usa ESATTAMENTE le chiavi definite nel JSON Schema; NON aggiungere MAI proprietà che non compaiono nello schema.\n"
            "- NON inventare nomi di proprietà. Se la proprietà non esiste nello schema, NON includerla.\n"
            + (f"- Le UNICHE proprietà ammesse al livello root sono: {_allowed_top}.\n" if _allowed_top else "")
            + "- Per ogni sotto-oggetto, usa SOLO le proprietà dichiarate nella sezione 'properties' dello schema per quel livello.\n"
            "- Se un campo non è disponibile nel testo: usa una stringa vuota (\"\") per stringhe, 0 per numeri, [] per array, {} per oggetti.\n"
            "- Se lo schema richiede campi in intestazione (es. date, amministrazione), compilali con i dati forniti.\n"
            "- ATTENZIONE: dove lo schema usa 'oneOf', scegli UNA SOLA variante e includi SOLO le proprietà di quella variante.\n"
            "- additionalProperties è FALSE: qualsiasi proprietà non prevista dallo schema causerà errore.\n"
        )
        admin_ctx = {}
        if admin:
            admin_ctx = {
                "pa_id": getattr(admin, "code", "") or "",
                "denominazione": getattr(admin, "name", "") or "",
                "codice_fiscale": getattr(admin, "cf", "") or "",
                "tipologia": getattr(admin, "type", "") or "",
            }

        # --- Pre-classify oneOf variant ---
        variant_hint = _select_oneof_variant_hint(schema_obj, admin, extracted_text, branch_hint)
        variant_instruction = ""
        if variant_hint:
            variant_instruction = f"\nVARIANTE CORRETTA DA USARE: {variant_hint}\nUsa SOLO le proprietà previste per questa variante.\n"

        # --- Load few-shot example ---
        example_block = _load_fewshot_example(schema_obj)

        schema_json = json.dumps(schema_obj, ensure_ascii=False)
        json_prompt = (
            "Genera un JSON valido e strettamente conforme al seguente JSON Schema.\n"
            f"{base_rules}\n"
            f"Contesto documento:\n- branch_hint: {branch_hint}\n- title: {title}\n- url: {url}\n"
            f"Dati amministrazione (se utili per intestazione): {json.dumps(admin_ctx, ensure_ascii=False)}\n"
            f"{variant_instruction}\n"
            "JSON Schema:\n"
            f"{schema_json}\n\n"
            f"{example_block}"
            "Testo estratto dal documento:\n"
            f"{extracted_text}\n"
        )

        last_raw = ""
        last_data: Any = None
        last_errors: list[str] = []
        meta: dict = {}
        prompt = json_prompt
        for attempt in range(max_attempts + 1):
            raw_out, meta = await client.chat_completion(prompt=prompt, max_tokens=3200)
            last_raw = raw_out
            try:
                data_obj = _extract_json_from_llm(raw_out)
            except Exception:
                if attempt >= max_attempts:
                    raise HTTPException(status_code=502, detail="llm_returned_invalid_json")
                prompt = (
                    "La tua risposta precedente NON era JSON valido.\n"
                    f"{base_rules}\n"
                    "Correggi e restituisci SOLO JSON valido.\n"
                    f"JSON Schema (per riferimento):\n{schema_json}\n\n"
                    "Risposta precedente:\n"
                    f"{last_raw}\n"
                )
                continue

            _sanitize_nulls_deep(data_obj, schema_obj, schema_obj)
            _repair_type_mismatches(data_obj, schema_obj, url=url, admin=admin, text=extracted_text, branch_hint=branch_hint)
            _strip_additional_properties(data_obj, schema_obj, schema_obj)
            _apply_prefill_in_place(schema_obj=schema_obj, data_obj=data_obj, admin=admin, today_ddmmyyyy=today)
            _apply_anno_prefill(data_obj, schema_obj, title, url)
            _fix_date_formats_deep(data_obj)
            _migrate_variant_data(data_obj, schema_obj, admin, extracted_text, branch_hint)
            _apply_variant_prefill(data_obj, schema_obj, admin, url, extracted_text, branch_hint)
            _strip_additional_properties(data_obj, schema_obj, schema_obj)
            valid, errs = _validate_against_schema(schema_obj=schema_obj, instance_obj=data_obj, max_errors=12)
            if valid:
                return data_obj, (meta or {})
            last_data = data_obj
            last_errors = errs
            if attempt >= max_attempts:
                raise HTTPException(status_code=502, detail={
                    "error": "validation_failed",
                    "errors": errs,
                    "_partial_data": last_data,
                    "_partial_meta": meta or {},
                })
            prompt = (
                "Il JSON precedente NON valida contro lo schema.\n"
                f"{base_rules}\n"
                f"{variant_instruction}\n"
                "Errori di validazione:\n"
                f"{json.dumps(errs, ensure_ascii=False)}\n\n"
                f"JSON Schema completo (per riferimento):\n{schema_json}\n\n"
                f"{example_block}"
                "JSON da correggere:\n"
                f"{json.dumps(last_data, ensure_ascii=False)}\n"
            )

        raise HTTPException(status_code=502, detail={
            "error": "validation_failed",
            "errors": last_errors,
            "_partial_data": last_data,
            "_partial_meta": meta or {},
        })

    def _get_schemas() -> list[dict[str, Any]]:
        root = _publishing_schemas_root()
        schemas = _list_publication_schemas(root)
        out: list[dict[str, Any]] = []
        for s in schemas:
            schema = s.get("schema")
            if isinstance(schema, dict) and pub.is_json_schema(schema):
                out.append(s)
        return out

    # --- Schema cache (in-memory, TTL 120s) ---
    _schemas_cache: dict[str, tuple[float, list[dict[str, Any]]]] = {}

    def _get_schemas_cached() -> list[dict[str, Any]]:
        import time as _time
        cache_key = "global"
        item = _schemas_cache.get(cache_key)
        if item:
            ts, val = item
            if (_time.monotonic() - ts) < 120:
                return val
        schemas = _get_schemas()
        _schemas_cache[cache_key] = (_time.monotonic(), schemas)
        return schemas

    @app.get("/api/publishing/schemas")
    async def publishing_schemas():
        schemas = _get_schemas_cached()
        return {"count": len(schemas), "schemas": [{"id": s.get("id"), "key": s.get("key"), "title": s.get("title"), "path": s.get("path")} for s in schemas]}

    @app.post("/api/publishing/evaluate-batch")
    async def publishing_evaluate_batch(req: PublishingEvaluateRequest):
        schemas = _get_schemas_cached()
        threshold = int(os.environ.get("PUBLISHING_SCORE_THRESHOLD", "50"))
        extractor = DocumentExtractor(
            timeout_sec=int(os.environ.get("PUBLISHING_DOWNLOAD_TIMEOUT_SEC", "25")),
            max_bytes=int(os.environ.get("PUBLISHING_MAX_DOC_BYTES", "26214400")),
        )
        branch_hint = req.branch_hint or ""
        branch_hint_norm = " ".join(branch_hint.lower().split())
        semaphore = asyncio.Semaphore(8)

        async def _evaluate_one(f: Any) -> dict[str, Any]:
            url = (f.url or "").strip()
            title = (f.title or "").strip()
            if not url:
                return {"url": "", "eligible": False, "error": "missing_url"}
            cache_key = f"eval::{branch_hint_norm}::{url.lower().strip()}"
            cached = _cache_get(cache_key, int(os.environ.get("PUBLISHING_EVAL_CACHE_TTL_SEC", "3600")))
            if cached is not None:
                return cached
            ext = pub.detect_ext(url, title)
            kind = ext or "file"
            allowed = {"pdf", "docx", "xls", "xlsx", "csv", "txt", "json"}
            if kind not in allowed:
                rec = {"url": url, "title": title, "ext": ext, "eligible": False, "error": "unsupported_type"}
                _cache_set(cache_key, rec)
                return rec

            # Fast path: if schema_key matches without downloading text
            # NOTE: keywords are always passed so that compat_score receives
            # the same parameter set regardless of which path is taken.
            keys = pub.schema_keys(branch_hint, url, title)
            fast_candidates = [s for s in schemas if str(s.get("key") or "").lower() in set(keys)] if keys else []
            if fast_candidates:
                fast_scored: list[dict[str, Any]] = []
                for s in fast_candidates:
                    schema = s.get("schema")
                    if not isinstance(schema, dict):
                        continue
                    kws_fast = pub.schema_keywords(schema)
                    score = pub.compat_score(
                        schema_key=str(s.get("key") or ""),
                        schema_title=str(s.get("title") or ""),
                        branch_hint=branch_hint,
                        url=url,
                        title=title,
                        text="",
                        keywords=kws_fast,
                    )
                    fast_scored.append({"schema_id": s.get("id"), "schema_key": s.get("key"), "schema_title": s.get("title"), "schema_path": s.get("path"), "score": score})
                fast_scored.sort(key=lambda x: int(x.get("score") or 0), reverse=True)
                if fast_scored and int(fast_scored[0].get("score") or 0) >= threshold:
                    rec = {"url": url, "title": title, "ext": ext, "schema_keys": keys, "eligible": True, "best": fast_scored[0], "candidates": fast_scored[:5]}
                    _cache_set(cache_key, rec)
                    return rec

            # Slow path: download snippet for text-based scoring
            snippet = ""
            async with semaphore:
                try:
                    doc = await cached_fetch_and_extract(extractor, url)
                    snippet = (doc.get("text") or "").strip()
                    if len(snippet) > 6000:
                        snippet = snippet[:6000]
                except Exception:
                    snippet = ""
            if not keys:
                keys = pub.infer_schema_keys(branch_hint=branch_hint, url=url, title=title, text=snippet)
            if not keys:
                rec = {"url": url, "title": title, "ext": ext, "eligible": False, "error": "documento_non_classificabile", "schema_keys": []}
                _cache_set(cache_key, rec)
                return rec
            candidates = [s for s in schemas if str(s.get("key") or "").lower() in set(keys)]
            if not candidates:
                rec = {"url": url, "title": title, "ext": ext, "eligible": False, "error": "schema_not_found", "schema_keys": keys}
                _cache_set(cache_key, rec)
                return rec
            scored: list[dict[str, Any]] = []
            for s in candidates:
                schema = s.get("schema")
                if not isinstance(schema, dict):
                    continue
                kws = pub.schema_keywords(schema)
                score = pub.compat_score(
                    schema_key=str(s.get("key") or ""),
                    schema_title=str(s.get("title") or ""),
                    branch_hint=branch_hint,
                    url=url,
                    title=title,
                    text=snippet,
                    keywords=kws,
                )
                scored.append({"schema_id": s.get("id"), "schema_key": s.get("key"), "schema_title": s.get("title"), "schema_path": s.get("path"), "score": score})
            scored.sort(key=lambda x: int(x.get("score") or 0), reverse=True)
            best_score = int(scored[0].get("score") or 0) if scored else 0
            best = scored[0] if scored else None
            eligible = best_score >= threshold
            rec = {"url": url, "title": title, "ext": ext, "schema_keys": keys, "eligible": eligible, "best": best, "candidates": scored[:5]}
            _cache_set(cache_key, rec)
            return rec

        # Evaluate all files in parallel (bounded by semaphore)
        out = await asyncio.gather(*[_evaluate_one(f) for f in req.files])
        out = list(out)
        logger.info("Publishing evaluate batch: files=%d eligible=%d", len(out), sum(1 for r in out if r.get("eligible")))
        return {"branch_hint": req.branch_hint, "count": len(out), "results": out}

    @app.post("/api/publishing/extract")
    async def publishing_extract(req: PublishingExtractRequest):
        url = (req.url or "").strip()
        if not url:
            raise HTTPException(status_code=400, detail="missing_url")
        schema_id = (req.schema_id or "").strip()
        if not schema_id:
            raise HTTPException(status_code=400, detail="missing_schema_id")
        cache_key = f"extract::{schema_id}::{url}"
        cached = _cache_get(cache_key, int(os.environ.get("PUBLISHING_EXTRACT_CACHE_TTL_SEC", "21600")))
        if isinstance(cached, dict):
            return cached
        root = _publishing_schemas_root()
        try:
            schema_rel = _publishing_schema_rel_path(schema_id)
            schema_path = _safe_join_under_root(root, schema_rel)
        except Exception:
            raise HTTPException(status_code=400, detail="invalid_schema_id")
        ok_schema, schema_obj, err_schema = _load_json_file(schema_path)
        if not ok_schema:
            raise HTTPException(status_code=400, detail=err_schema or "invalid_schema_json")
        if not pub.is_json_schema(schema_obj):
            raise HTTPException(status_code=400, detail="not_a_json_schema")

        extractor = DocumentExtractor(
            timeout_sec=int(os.environ.get("PUBLISHING_EXTRACT_TIMEOUT_SEC", "60")),
            max_bytes=int(os.environ.get("PUBLISHING_MAX_DOC_BYTES", "26214400")),
        )
        try:
            doc = await cached_fetch_and_extract(extractor, url)
        except Exception as e:
            raise HTTPException(status_code=400, detail={"error": "extract_failed", "detail": str(e)})
        text = (doc.get("text") or "").strip()
        if not text:
            raise HTTPException(status_code=400, detail="empty_extracted_text")
        if len(text) > 120000:
            text = text[:120000]

        api_key = (os.environ.get("GROQ_API_KEY") or "").strip()
        base_url = (os.environ.get("GROQ_API_BASE_URL") or "").strip()
        if not api_key and _is_local_llm_base_url(base_url):
            api_key = "local"
        if not api_key:
            raise HTTPException(status_code=503, detail="GROQ_API_KEY missing")

        client = GroqClient.from_env(api_key)
        admin = None
        pa_id = (req.pa_id or "").strip()
        if pa_id:
            try:
                admin = ipa_service.find_by_code(pa_id)
            except Exception:
                admin = None
        try:
            data_obj, meta = await _llm_json_with_repair(
                client=client,
                schema_obj=schema_obj,
                extracted_text=text[:12000],
                branch_hint=(req.branch_hint or "").strip(),
                url=url,
                title=(req.title or "").strip(),
                admin=admin,
            )
            validation_warnings: list[str] = []
        except HTTPException as he:
            # If validation_failed, return partial result with the best data we got
            detail = he.detail if isinstance(he.detail, dict) else {}
            if detail.get("error") == "validation_failed" and he.status_code == 502:
                # Use the last attempted data from _llm_json_with_repair
                data_obj = detail.get("_partial_data") or {}
                meta = detail.get("_partial_meta") or {}
                # Apply sanitization & prefill on partial data (like the happy path does)
                today = datetime.now().strftime("%d/%m/%Y")
                _sanitize_nulls_deep(data_obj, schema_obj, schema_obj)
                _repair_type_mismatches(data_obj, schema_obj, url=url, admin=admin, text=text[:12000], branch_hint=(req.branch_hint or "").strip())
                _strip_additional_properties(data_obj, schema_obj, schema_obj)
                _apply_prefill_in_place(schema_obj=schema_obj, data_obj=data_obj, admin=admin, today_ddmmyyyy=today)
                _apply_anno_prefill(data_obj, schema_obj, (req.title or ""), url)
                _fix_date_formats_deep(data_obj)
                _migrate_variant_data(data_obj, schema_obj, admin, text[:12000], (req.branch_hint or "").strip())
                _apply_variant_prefill(data_obj, schema_obj, admin, url, text[:12000], (req.branch_hint or "").strip())
                _strip_additional_properties(data_obj, schema_obj, schema_obj)
                validation_warnings = [e for e in detail.get("errors", [])[:6] if isinstance(e, str)]
                logger.warning("Publishing extract partial: using last LLM data, warnings=%d", len(validation_warnings))
            else:
                raise
        except Exception as e:
            raise HTTPException(status_code=502, detail={"error": "llm_failed", "detail": _llm_error_msg(e)})

        report_prompt = (
            "Trasforma i dati JSON validati in una spiegazione leggibile per la pubblicazione.\n"
            "Rispondi in Markdown, in italiano.\n\n"
            f"Schema:\n{json.dumps(schema_obj, ensure_ascii=False)}\n\n"
            f"Dati:\n{json.dumps(data_obj, ensure_ascii=False)}\n"
        )
        try:
            report, meta_r = await client.chat_completion(prompt=report_prompt, max_tokens=1200)
        except Exception:
            report = ""
            meta_r = {}

        used_meta = meta_r or meta or {}
        completeness = _compute_completeness_score(schema_obj, data_obj)
        status = "partial" if validation_warnings else "success"
        logger.info("Publishing extract %s url=%s schema=%s model=%s completeness=%d%%", status, url, str(schema_path), (used_meta or {}).get("model"), completeness.get("pct", 0))
        result = {
            "status": status,
            "schema": schema_obj,
            "data": data_obj,
            "report": report,
            "completeness": completeness,
            "validation_warnings": validation_warnings,
            "meta": {
                **(used_meta or {}),
                "url": url,
                "schema_title": schema_obj.get("title") if isinstance(schema_obj, dict) else "",
                "schema_file": str(schema_path.relative_to(root)),
            },
        }
        _cache_set(cache_key, result)
        return result

    @app.post("/api/publishing/upload")
    async def publishing_upload(
        file: UploadFile = File(...),
        branch_hint: str = Form(""),
        schema_id: str = Form(""),
    ):
        raw = await file.read()
        if not raw:
            raise HTTPException(status_code=400, detail="empty_file")
        filename = (file.filename or "").strip()
        ext = pub.detect_ext(filename, filename)
        if not ext:
            ext = pub.detect_ext("", filename)

        schemas = _get_schemas_cached()
        keys = pub.schema_keys(branch_hint, filename, filename)

        extractor = DocumentExtractor(
            timeout_sec=int(os.environ.get("PUBLISHING_EXTRACT_TIMEOUT_SEC", "60")),
            max_bytes=int(os.environ.get("PUBLISHING_MAX_DOC_BYTES", "26214400")),
        )
        doc = extractor.extract_from_bytes(data=raw, filename=filename, content_type=(file.content_type or ""))
        text = (doc.get("text") or "").strip()
        if not text:
            raise HTTPException(status_code=400, detail="empty_extracted_text")

        if not keys:
            keys = pub.infer_schema_keys(branch_hint=branch_hint, url=filename, title=filename, text=text[:6000])
        if not keys:
            raise HTTPException(status_code=400, detail="documento_non_classificabile")
        candidates = [s for s in schemas if str(s.get("key") or "").lower() in set(keys)]
        if not candidates:
            raise HTTPException(status_code=400, detail="schema_not_found")

        if not schema_id:
            scored: list[dict[str, Any]] = []
            for s in candidates:
                schema = s.get("schema")
                if not isinstance(schema, dict):
                    continue
                kws = pub.schema_keywords(schema)
                score = pub.compat_score(
                    schema_key=str(s.get("key") or ""),
                    schema_title=str(s.get("title") or ""),
                    branch_hint=branch_hint,
                    url=filename,
                    title=filename,
                    text=text[:6000],
                    keywords=kws,
                )
                scored.append({"schema_id": s.get("id"), "score": score})
            scored.sort(key=lambda x: int(x.get("score") or 0), reverse=True)
            schema_id = str((scored[0] or {}).get("schema_id") or "")
        if not schema_id:
            raise HTTPException(status_code=400, detail="missing_schema_id")

        root = _publishing_schemas_root()
        try:
            schema_rel = _publishing_schema_rel_path(schema_id)
            schema_path = _safe_join_under_root(root, schema_rel)
        except Exception:
            raise HTTPException(status_code=400, detail="invalid_schema_id")
        ok_schema, schema_obj, err_schema = _load_json_file(schema_path)
        if not ok_schema:
            raise HTTPException(status_code=400, detail=err_schema or "invalid_schema_json")
        if not pub.is_json_schema(schema_obj):
            raise HTTPException(status_code=400, detail="not_a_json_schema")

        api_key = (os.environ.get("GROQ_API_KEY") or "").strip()
        base_url = (os.environ.get("GROQ_API_BASE_URL") or "").strip()
        if not api_key and _is_local_llm_base_url(base_url):
            api_key = "local"
        if not api_key:
            raise HTTPException(status_code=503, detail="GROQ_API_KEY missing")

        client = GroqClient.from_env(api_key)
        try:
            data_obj, meta = await _llm_json_with_repair(
                client=client,
                schema_obj=schema_obj,
                extracted_text=text[:12000],
                branch_hint=branch_hint,
                url=filename,
                title=filename,
                admin=None,
            )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=502, detail={"error": "llm_failed", "detail": _llm_error_msg(e)})

        report_prompt = (
            "Trasforma i dati JSON validati in una spiegazione leggibile per la pubblicazione.\n"
            "Rispondi in Markdown, in italiano.\n\n"
            f"Schema:\n{json.dumps(schema_obj, ensure_ascii=False)}\n\n"
            f"Dati:\n{json.dumps(data_obj, ensure_ascii=False)}\n"
        )
        try:
            report, meta_r = await client.chat_completion(prompt=report_prompt, max_tokens=1200)
        except Exception:
            report = ""
            meta_r = {}

        used_meta = meta_r or meta or {}
        completeness = _compute_completeness_score(schema_obj, data_obj)
        return {
            "status": "success",
            "schema": schema_obj,
            "data": data_obj,
            "report": report,
            "completeness": completeness,
            "meta": {
                **(used_meta or {}),
                "filename": filename,
                "ext": ext,
                "schema_title": schema_obj.get("title") if isinstance(schema_obj, dict) else "",
                "schema_file": str(schema_path.relative_to(root)),
            },
        }

    return app
