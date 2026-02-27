from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from typing import Iterable, Optional, Tuple
from urllib.parse import parse_qsl, urlencode, urljoin, urlparse, urlunparse


_TRACKING_KEYS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid", "fbclid"}
_FILE_EXT = {
    ".pdf",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".odt",
    ".ods",
    ".odp",
    ".csv",
    ".xml",
    ".p7m",
    ".zip",
    ".7z",
    ".rar",
    ".rtf",
    ".txt",
}


def stable_id(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:24]


def normalize_url(raw: str) -> Optional[str]:
    raw = (raw or "").strip()
    if not raw:
        return None
    if raw.startswith("javascript:") or raw.startswith("mailto:") or raw.startswith("tel:"):
        return None
    p = urlparse(raw)
    if not p.scheme:
        return None
    if p.scheme not in {"http", "https"}:
        return None
    q = [(k, v) for (k, v) in parse_qsl(p.query, keep_blank_values=True) if k.lower() not in _TRACKING_KEYS]
    query = urlencode(q, doseq=True)
    path = re.sub(r"/{2,}", "/", p.path or "/")
    if path != "/" and path.endswith("/"):
        path = path[:-1]
    return urlunparse((p.scheme.lower(), p.netloc.lower(), path, "", query, ""))


def absolutize(base: str, href: str) -> Optional[str]:
    try:
        abs_url = urljoin(base, href)
    except Exception:
        return None
    return normalize_url(abs_url)


def is_file_url(url: str) -> bool:
    p = urlparse(url)
    lower = (p.path or "").lower()
    if any(lower.endswith(ext) for ext in _FILE_EXT):
        return True
    for ext in _FILE_EXT:
        needle = ext.lower()
        if needle in lower and re.search(re.escape(needle) + r"($|[/?#])", lower):
            return True
    return False


def looks_like_file_url(url: str) -> bool:
    if is_file_url(url):
        return True
    p = urlparse(url)
    path = (p.path or "").lower()
    if "/documents/" in path:
        return True
    if "/download" in path or "/downloads" in path:
        return True
    q = {k.lower(): v for (k, v) in parse_qsl(p.query, keep_blank_values=True)}
    for k in ("download", "attachment", "att", "file", "filename"):
        if k in q:
            return True
    return False


def is_ignored_title(title: str | None) -> bool:
    t = (title or "").strip()
    return t in {"-", "–", "—"}


def same_scope(root_url: str, candidate_url: str) -> bool:
    r = urlparse(root_url)
    c = urlparse(candidate_url)
    if r.netloc.lower() != c.netloc.lower():
        return False
    root_path = (r.path or "/").rstrip("/")
    cand_path = (c.path or "/").rstrip("/")
    if root_path and root_path != "/" and not cand_path.startswith(root_path):
        return False
    return True


@dataclass(frozen=True)
class CircuitState:
    open_until_epoch: float = 0.0
    failures: int = 0
