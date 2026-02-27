from __future__ import annotations

import asyncio
import json
import os
import re
import time
import uuid
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, AsyncIterator, Dict, List, Optional
from urllib.parse import urlparse

import httpx
from elasticsearch import Elasticsearch
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from pypdf import PdfReader


def utcnow_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def make_es() -> Elasticsearch:
    url = os.environ.get("ELASTICSEARCH_URL", "http://elasticsearch:9200")
    return Elasticsearch(url)


def rag_index_name() -> str:
    return os.environ.get("RAG_ES_INDEX", "rag-chunks")


def rag_embeddings_enabled() -> bool:
    v = (os.environ.get("RAG_EMBEDDINGS_ENABLED") or "").strip().lower()
    if v in {"0", "false", "no", "off"}:
        return False
    if v in {"1", "true", "yes", "on"}:
        return True
    base_url = (os.environ.get("EMBEDDINGS_API_BASE_URL") or "").strip()
    api_key = (os.environ.get("EMBEDDINGS_API_KEY") or "").strip()
    model = (os.environ.get("EMBEDDINGS_MODEL") or "").strip()
    return bool(base_url and api_key and model)


def rag_auth_enabled() -> bool:
    v = (os.environ.get("RAG_AUTH_ENABLED", "true") or "").strip().lower()
    return v not in {"0", "false", "no", "off"}


def rag_token() -> str:
    return (os.environ.get("RAG_SERVICE_TOKEN") or "").strip()


def require_internal_auth(req: Request) -> None:
    if not rag_auth_enabled():
        return
    token = rag_token()
    if not token:
        raise HTTPException(status_code=503, detail="RAG_SERVICE_TOKEN missing")
    got = (req.headers.get("authorization") or "").strip()
    if got.lower().startswith("bearer "):
        got = got[7:].strip()
    if got != token:
        raise HTTPException(status_code=401, detail="Unauthorized")


def _tokenize(text: str) -> List[str]:
    out: List[str] = []
    buff: List[str] = []
    for ch in (text or ""):
        if ch.isalnum():
            buff.append(ch.lower())
        else:
            if buff:
                out.append("".join(buff))
                buff = []
    if buff:
        out.append("".join(buff))
    return out


def _normalize_text(text: str) -> str:
    t = (text or "").strip().lower()
    if not t:
        return ""
    t = unicodedata.normalize("NFKD", t)
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    out: List[str] = []
    prev_space = False
    for ch in t:
        if ch.isalnum():
            out.append(ch)
            prev_space = False
        else:
            if not prev_space:
                out.append(" ")
                prev_space = True
    return "".join(out).strip()


def _is_generic_document_question(q_norm: str) -> bool:
    q = (q_norm or "").strip().lower()
    if not q:
        return False
    has_doc = any(w in q for w in ["documento", "file", "questo documento", "questo file", "document"])
    has_summary = any(w in q for w in ["riassum", "sintesi", "panoram", "cosa contiene", "contenuto", "summary", "abstract"])
    if has_doc and has_summary:
        return True
    if "questo documento" in q and ("riassum" in q or "cosa contiene" in q or "contenuto" in q):
        return True
    return False


def _clean_text_preserve_lines(text: str) -> str:
    if not text:
        return ""
    t = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [" ".join(line.split()) for line in t.split("\n")]
    cleaned: List[str] = []
    blank = 0
    for line in lines:
        if not line:
            blank += 1
            if blank <= 1:
                cleaned.append("")
            continue
        blank = 0
        cleaned.append(line)
    return "\n".join(cleaned).strip()


def _expand_query_tokens(tokens: List[str]) -> List[str]:
    base = [t for t in tokens if t]
    s = set(base)
    if "costi" in s:
        s.add("spese")
        s.add("oneri")
    if "personale" in s:
        s.add("dipendente")
        s.add("retribuzioni")
        s.add("stipendi")
        s.add("salari")
    if "spese" in s and "personale" in s:
        s.add("spesepersonale")
    return list(s)


def _lexical_score(query_norm: str, content_norm: str) -> float:
    if not query_norm or not content_norm:
        return 0.0
    q_toks = _expand_query_tokens(_tokenize(query_norm))
    if not q_toks:
        return 0.0
    c = content_norm
    hits = 0
    for t in q_toks:
        if t and t in c:
            hits += 1
    score = float(hits)
    if "spese" in q_toks and "personale" in q_toks and ("spese per il personale" in c or "spese personale" in c):
        score += 3.0
    if ("costi" in q_toks or "spese" in q_toks) and any(ch.isdigit() for ch in c):
        score += 0.5
    return score


_CIT_RE = re.compile(r"\[(\d{1,3})\]")
_NUM_RE = re.compile(r"(?<!\[)\b\d[\d\.\,\s]*\d\b(?!\])|\b\d{2,}\b")
# Pattern to detect numbered list markers like "10." at the start of a line
_LIST_MARKER_RE = re.compile(r"^\s*\d{1,4}[\.\)\-]\s")
# Numbers that are just list ordinals (e.g., "10" from "10. Item")
_ORDINAL_RE = re.compile(r"^\d{1,4}$")


def _extract_citations(text: str) -> List[int]:
    out: List[int] = []
    for m in _CIT_RE.finditer(text or ""):
        try:
            out.append(int(m.group(1)))
        except Exception:
            continue
    return out


def _extract_numbers(text: str) -> List[str]:
    """Extract numbers from text, excluding list ordinals (e.g. '10.' at line start)."""
    s = (text or "")
    s = _CIT_RE.sub("", s)
    # If the line starts with a list marker, strip it before extracting numbers
    stripped = s.lstrip()
    list_ordinal = None
    m_list = _LIST_MARKER_RE.match(stripped)
    if m_list:
        # Extract the ordinal number to exclude it
        ordinal_match = re.match(r"\s*(\d{1,4})", stripped)
        if ordinal_match:
            list_ordinal = ordinal_match.group(1)
    out: List[str] = []
    for m in _NUM_RE.finditer(s):
        tok = (m.group(0) or "").strip()
        if tok:
            # Skip the list ordinal number
            if list_ordinal and tok == list_ordinal:
                continue
            out.append(tok)
    return out


def _digits_only(text: str) -> str:
    return re.sub(r"\D+", "", text or "")


def _extract_number_signatures(text: str) -> set[str]:
    sigs: set[str] = set()
    for tok in _extract_numbers(text or ""):
        d = _digits_only(tok)
        if len(d) >= 2:
            sigs.add(d)
    return sigs


def _validate_answer_against_sources(answer: str, *, retrieved: List[Dict[str, Any]]) -> tuple[str, List[Dict[str, Any]]]:
    idx_to_sigs: Dict[int, set[str]] = {}
    for i, r in enumerate(retrieved, start=1):
        content = r.get("content") or ""
        idx_to_sigs[i] = _extract_number_signatures(str(content))

    issues: List[Dict[str, Any]] = []
    lines = (answer or "").splitlines()
    out_lines: List[str] = []
    for line in lines:
        stripped = line.strip()
        # Skip headings and horizontal rules — they are structural, not factual
        if stripped.startswith("#") or stripped == "---" or stripped == "":
            out_lines.append(line)
            continue
        nums = _extract_numbers(line)
        if not nums:
            out_lines.append(line)
            continue
        cits = _extract_citations(line)
        if not cits:
            new_line = line
            for n in nums:
                new_line = new_line.replace(n, "Dato non disponibile")
            if new_line != line:
                issues.append({"type": "missing_citation_for_number", "line": line})
            out_lines.append(new_line)
            continue
        union: set[str] = set()
        for c in cits:
            union |= idx_to_sigs.get(int(c), set())
        new_line = line
        changed = False
        for n in nums:
            sig = _digits_only(n)
            if len(sig) >= 2 and sig not in union:
                new_line = new_line.replace(n, "Dato non disponibile")
                changed = True
                issues.append({"type": "number_not_in_sources", "number": n, "citations": cits, "line": line})
        out_lines.append(new_line)
        if changed:
            continue

    validated = "\n".join(out_lines).strip()
    if issues:
        note = (
            "Nota di trasparenza: alcuni valori presenti nella bozza non sono stati riportati perché non verificabili "
            "nei documenti citati.\n"
        )
        validated = note + "\n" + (validated or "")
    return validated, issues


@dataclass(frozen=True)
class EmbeddingsClient:
    api_key: str
    base_url: str
    model: str
    timeout_sec: int = 60

    @classmethod
    def from_env(cls) -> "EmbeddingsClient":
        base_url = (os.environ.get("EMBEDDINGS_API_BASE_URL") or "").strip().rstrip("/")
        api_key = (os.environ.get("EMBEDDINGS_API_KEY") or "").strip()
        model = (os.environ.get("EMBEDDINGS_MODEL") or "").strip()
        timeout = int(os.environ.get("EMBEDDINGS_TIMEOUT_SEC", "60"))
        if not base_url:
            raise RuntimeError("EMBEDDINGS_API_BASE_URL missing")
        if not api_key:
            raise RuntimeError("EMBEDDINGS_API_KEY missing")
        if not model:
            raise RuntimeError("EMBEDDINGS_MODEL missing")
        return cls(api_key=api_key, base_url=base_url, model=model, timeout_sec=timeout)

    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        url = f"{self.base_url}/embeddings"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload: Dict[str, Any] = {"model": self.model, "input": texts}
        async with httpx.AsyncClient(timeout=float(self.timeout_sec)) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
        items = data.get("data") if isinstance(data, dict) else None
        if not isinstance(items, list) or not items:
            raise RuntimeError("Invalid embeddings response")
        out: List[List[float]] = []
        for it in items:
            emb = it.get("embedding") if isinstance(it, dict) else None
            if not isinstance(emb, list) or not emb:
                raise RuntimeError("Invalid embedding vector")
            out.append([float(x) for x in emb])
        return out

    async def embed_one(self, text: str) -> List[float]:
        vecs = await self.embed_texts([text])
        return vecs[0]


def ensure_rag_index(es: Elasticsearch, *, dims: int) -> None:
    idx = rag_index_name()
    if es.indices.exists(index=idx):
        existing_dims: int | None = None
        try:
            m = es.indices.get_mapping(index=idx)
            props = (((m.get(idx) or {}).get("mappings") or {}).get("properties") or {})
            emb = props.get("embedding") if isinstance(props, dict) else None
            existing_dims = emb.get("dims") if isinstance(emb, dict) else None
        except Exception:
            existing_dims = None
        if isinstance(existing_dims, int) and existing_dims != int(dims):
            raise RuntimeError(f"RAG index dims mismatch: existing={existing_dims}, requested={dims}")
        try:
            properties: Dict[str, Any] = {
                "content_norm": {"type": "text"},
                "doc_title_norm": {"type": "text"},
            }
            if existing_dims is None:
                properties["embedding"] = {"type": "dense_vector", "dims": int(dims), "index": True, "similarity": "cosine"}
            es.indices.put_mapping(
                index=idx,
                properties=properties,
            )
        except Exception:
            pass
        return
    es.indices.create(
        index=idx,
        mappings={
            "properties": {
                "session_id": {"type": "keyword"},
                "pa_id": {"type": "keyword"},
                "root_url": {"type": "keyword"},
                "doc_url": {"type": "keyword"},
                "doc_title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "doc_title_norm": {"type": "text"},
                "doc_type": {"type": "keyword"},
                "tags": {"type": "keyword"},
                "chunk_id": {"type": "keyword"},
                "chunk_index": {"type": "integer"},
                "content": {"type": "text"},
                "content_norm": {"type": "text"},
                "embedding": {"type": "dense_vector", "dims": dims, "index": True, "similarity": "cosine"},
                "created_at": {"type": "date"},
            }
        },
        settings={"index.refresh_interval": "5s"},
    )


def ensure_rag_index_text(es: Elasticsearch) -> None:
    idx = rag_index_name()
    if es.indices.exists(index=idx):
        try:
            es.indices.put_mapping(
                index=idx,
                properties={
                    "content_norm": {"type": "text"},
                    "doc_title_norm": {"type": "text"},
                },
            )
        except Exception:
            pass
        return
    es.indices.create(
        index=idx,
        mappings={
            "properties": {
                "session_id": {"type": "keyword"},
                "pa_id": {"type": "keyword"},
                "root_url": {"type": "keyword"},
                "doc_url": {"type": "keyword"},
                "doc_title": {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "doc_title_norm": {"type": "text"},
                "doc_type": {"type": "keyword"},
                "tags": {"type": "keyword"},
                "chunk_id": {"type": "keyword"},
                "chunk_index": {"type": "integer"},
                "content": {"type": "text"},
                "content_norm": {"type": "text"},
                "created_at": {"type": "date"},
            }
        },
        settings={"index.refresh_interval": "5s"},
    )


def _extract_text_from_html(html: str) -> str:
    from html.parser import HTMLParser

    class _TextParser(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self._skip_depth = 0
            self._parts: List[str] = []

        def handle_starttag(self, tag, attrs):
            if tag in {"script", "style", "noscript", "svg"}:
                self._skip_depth += 1

        def handle_endtag(self, tag):
            if tag in {"script", "style", "noscript", "svg"} and self._skip_depth > 0:
                self._skip_depth -= 1

        def handle_data(self, data):
            if self._skip_depth > 0:
                return
            if data:
                self._parts.append(data)

    p = _TextParser()
    p.feed(html)
    text = " ".join(p._parts)
    return " ".join(text.split())


def _is_probably_pdf(content_type: str, first_bytes: bytes) -> bool:
    ct = (content_type or "").lower()
    if "application/pdf" in ct:
        return True
    return first_bytes[:4] == b"%PDF"


def _extract_text_from_pdf_bytes(data: bytes, *, max_pages: int = 30) -> str:
    import io

    reader = PdfReader(io.BytesIO(data))
    out: List[str] = []
    pages = min(len(reader.pages), max_pages)
    for i in range(pages):
        try:
            t = reader.pages[i].extract_text() or ""
        except Exception:
            t = ""
        if t:
            out.append(t)
    return "\n".join(out).strip()


@dataclass(frozen=True)
class DocumentExtractor:
    timeout_sec: int = 60
    max_bytes: int = 26_214_400

    async def fetch_and_extract(self, url: str) -> Dict[str, Any]:
        u = (url or "").strip()
        p = urlparse(u)
        if not p.scheme or not p.netloc:
            raise ValueError("URL non valido")
        headers = {"User-Agent": "rag-service/1.0", "Accept": "*/*"}
        async with httpx.AsyncClient(timeout=float(self.timeout_sec), follow_redirects=True) as client:
            r = await client.get(u, headers=headers)
            r.raise_for_status()
            raw = await r.aread()
            raw = raw[: self.max_bytes]
            ct = str((r.headers.get("content-type") or "")).lower()
        first = raw[:16]
        if _is_probably_pdf(ct, first):
            text = _extract_text_from_pdf_bytes(raw, max_pages=30)
            kind = "pdf"
        elif "text/html" in ct or first.lstrip().startswith(b"<!doctype") or first.lstrip().startswith(b"<html"):
            html = raw.decode("utf-8", errors="replace")
            text = _extract_text_from_html(html)
            kind = "html"
        else:
            text = raw.decode("utf-8", errors="replace")
            kind = "text"
        text = (text or "").strip()
        if not text:
            raise RuntimeError("Contenuto non estraibile (vuoto)")
        return {"url": str(getattr(r, "url", u)), "content_type": ct, "kind": kind, "text": text}


def chunk_text(text: str, *, max_chars: int = 900, overlap: int = 120) -> List[str]:
    t = _clean_text_preserve_lines(text)
    if not t or max_chars <= 0:
        return []
    max_chunks = int(os.environ.get("RAG_CHUNK_MAX_CHUNKS", "300"))
    chunks: List[str] = []
    paras = [p.strip() for p in t.split("\n\n") if p.strip()]
    carry = ""

    def with_carry(piece: str) -> str:
        nonlocal carry
        p = (piece or "").strip()
        if not p:
            return ""
        if not carry or overlap <= 0:
            return p[:max_chars].strip()
        allowed = max(0, int(max_chars) - len(p) - 1)
        tail = carry[-allowed:] if allowed > 0 else ""
        combined = (tail + "\n" + p).strip() if tail else p
        return combined[:max_chars].strip()

    for p in paras:
        if not p:
            continue
        if len(p) > max_chars:
            start = 0
            while start < len(p):
                end = min(len(p), start + max_chars)
                piece = p[start:end].strip()
                if piece:
                    c = with_carry(piece)
                    chunks.append(c)
                    carry = c[-overlap:] if overlap > 0 else ""
                    if len(chunks) >= max_chunks:
                        return chunks
                if end >= len(p):
                    break
                start = max(0, end - overlap)
            continue
        if not chunks:
            cur = p
        else:
            cur = chunks[-1]
        if len(cur) + 2 + len(p) <= max_chars:
            if chunks:
                chunks[-1] = (cur + "\n\n" + p).strip()
            else:
                chunks.append(p)
        else:
            chunks.append(with_carry(p))
        carry = chunks[-1][-overlap:] if overlap > 0 else ""
        if len(chunks) >= max_chunks:
            break
    return chunks


class CreateSessionDocument(BaseModel):
    url: str
    title: str | None = None
    doc_type: str | None = None
    tags: List[str] | None = None
    date: str | None = None


class ValidateDocumentsRequest(BaseModel):
    documents: List[CreateSessionDocument]


class ValidateDocResult(BaseModel):
    url: str
    title: str
    ok: bool
    chars: int
    truncated: bool
    error: str | None = None


class ValidateDocumentsResponse(BaseModel):
    results: List[ValidateDocResult]
    all_ok: bool
    total_chars: int


class CreateSessionRequest(BaseModel):
    pa_id: str
    root_url: str | None = None
    documents: List[CreateSessionDocument]


class CreateSessionResponse(BaseModel):
    session_id: str
    created_at: str
    sources: int
    chunks: int
    chat_url: str


class ChatMessageRequest(BaseModel):
    message: str
    top_k: int | None = 8


def _sse_event(event: str, data: Any) -> bytes:
    payload = json.dumps(data, ensure_ascii=False)
    return f"event: {event}\ndata: {payload}\n\n".encode("utf-8")

def _compact_text_for_prompt(text: str, *, max_chars: int) -> str:
    t = (text or "").replace("\x00", " ").strip()
    if not t:
        return ""
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    if len(t) > max_chars:
        t = t[: max_chars].rstrip()
    return t


def _build_prompt_context(
    retrieved: List[Dict[str, Any]],
    *,
    max_total_chars: int,
    max_chunk_chars: int,
    max_chunks: int,
) -> tuple[str, List[Dict[str, Any]]]:
    max_total_chars = max(2000, int(max_total_chars))
    max_chunk_chars = max(300, int(max_chunk_chars))
    max_chunks = max(1, int(max_chunks))
    parts: List[str] = []
    used: List[Dict[str, Any]] = []
    total = 0
    for i, r in enumerate(retrieved[:max_chunks], start=1):
        doc_url = r.get("doc_url") or ""
        doc_title = r.get("doc_title") or doc_url
        content = _compact_text_for_prompt(str(r.get("content") or ""), max_chars=max_chunk_chars)
        if not content:
            continue
        piece = f"[{i}] {doc_title}\n{content}\n"
        if total + len(piece) > max_total_chars:
            remain = max_total_chars - total
            if remain <= 0:
                break
            parts.append(piece[:remain])
            used.append(r)
            total = max_total_chars
            break
        parts.append(piece)
        used.append(r)
        total += len(piece)
        if total >= max_total_chars:
            break
    return "".join(parts), used


@dataclass(frozen=True)
class GroqStreamer:
    api_key: str
    base_url: str
    model: str
    timeout_sec: int

    @classmethod
    def from_env(cls) -> "GroqStreamer":
        key = (os.environ.get("GROQ_API_KEY") or "").strip()
        if not key:
            raise RuntimeError("GROQ_API_KEY missing")
        base = (os.environ.get("GROQ_API_BASE_URL") or "https://api.groq.com/openai/v1").rstrip("/")
        model = (os.environ.get("GROQ_MODEL") or "llama-3.3-70b-versatile").strip()
        timeout = int(os.environ.get("GROQ_TIMEOUT_SEC", "120"))
        return cls(api_key=key, base_url=base, model=model, timeout_sec=timeout)

    async def stream_chat(self, *, messages: List[Dict[str, str]], max_tokens: int = 900) -> AsyncIterator[str]:
        url = f"{self.base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json", "Accept": "text/event-stream"}
        payload: Dict[str, Any] = {
            "model": self.model,
            "temperature": 0.1,
            "stream": True,
            "messages": messages,
            "max_tokens": int(max_tokens),
        }
        async with httpx.AsyncClient(timeout=float(self.timeout_sec)) as client:
            async with client.stream("POST", url, headers=headers, json=payload) as r:
                r.raise_for_status()
                async for line in r.aiter_lines():
                    if not line:
                        continue
                    if not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        return
                    try:
                        obj = json.loads(data)
                    except Exception:
                        continue
                    choices = obj.get("choices") if isinstance(obj, dict) else None
                    if not isinstance(choices, list) or not choices:
                        continue
                    delta = choices[0].get("delta") if isinstance(choices[0], dict) else None
                    content = delta.get("content") if isinstance(delta, dict) else None
                    if isinstance(content, str) and content:
                        yield content

    async def complete_chat(self, *, messages: List[Dict[str, str]], max_tokens: int = 900) -> tuple[str, str]:
        url = f"{self.base_url}/chat/completions"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json", "Accept": "application/json"}
        payload: Dict[str, Any] = {
            "model": self.model,
            "temperature": 0.1,
            "stream": False,
            "messages": messages,
            "max_tokens": int(max_tokens),
        }
        async with httpx.AsyncClient(timeout=float(self.timeout_sec)) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
        model = ""
        if isinstance(data, dict) and isinstance(data.get("model"), str):
            model = data.get("model") or ""
        choices = data.get("choices") if isinstance(data, dict) else None
        if not isinstance(choices, list) or not choices:
            raise RuntimeError("Invalid chat response")
        msg = choices[0].get("message") if isinstance(choices[0], dict) else None
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError("Empty chat content")
        return content.strip(), model.strip()


async def _retrieve_chunks(
    es: Elasticsearch,
    embedder: EmbeddingsClient | None,
    *,
    session_id: str,
    query: str,
    top_k: int,
) -> List[Dict[str, Any]]:
    idx = rag_index_name()
    q = (query or "").strip()
    if not q:
        return []
    q_norm = _normalize_text(q)
    q_toks = _expand_query_tokens(_tokenize(q_norm))
    q_lex = " ".join(q_toks) if q_toks else q_norm

    cand = max(8, min(40, int(top_k) * 6))
    knn_hits: List[Dict[str, Any]] = []
    bm25_hits: List[Dict[str, Any]] = []

    if embedder is not None:
        try:
            q_vec = await embedder.embed_one(q)
            body = {
                "size": int(cand),
                "knn": {
                    "field": "embedding",
                    "query_vector": q_vec,
                    "k": int(cand),
                    "num_candidates": min(400, int(cand) * 20),
                    "filter": [{"term": {"session_id": session_id}}],
                },
                "_source": ["doc_url", "doc_title", "doc_type", "tags", "chunk_id", "chunk_index", "content", "content_norm"],
            }
            r = es.search(index=idx, body=body)
            hits = (((r.get("hits") or {}).get("hits")) or [])
            for h in hits:
                src = h.get("_source") or {}
                knn_hits.append({"_id": h.get("_id"), "score": float(h.get("_score") or 0.0), **src})
        except Exception:
            knn_hits = []

    try:
        body = {
            "size": int(cand),
            "query": {
                "bool": {
                    "filter": [{"term": {"session_id": session_id}}],
                    "should": [
                        {"match": {"content_norm": {"query": q_lex, "operator": "and"}}},
                        {"match": {"content": {"query": q_lex, "operator": "and"}}},
                        {"match_phrase": {"content_norm": {"query": q_norm, "slop": 2}}},
                        {"match": {"doc_title_norm": {"query": q_norm}}},
                    ],
                    "minimum_should_match": 1,
                }
            },
            "_source": ["doc_url", "doc_title", "doc_type", "tags", "chunk_id", "chunk_index", "content", "content_norm"],
        }
        r = es.search(index=idx, body=body)
        hits = (((r.get("hits") or {}).get("hits")) or [])
        for h in hits:
            src = h.get("_source") or {}
            bm25_hits.append({"_id": h.get("_id"), "score": float(h.get("_score") or 0.0), **src})
    except Exception:
        bm25_hits = []

    def rrf_rank(hits: List[Dict[str, Any]], k: int = 60) -> Dict[str, float]:
        scores: Dict[str, float] = {}
        for rank, h in enumerate(hits, start=1):
            hid = str(h.get("_id") or "")
            if not hid:
                continue
            scores[hid] = scores.get(hid, 0.0) + 1.0 / float(k + rank)
        return scores

    rrf_knn = rrf_rank(knn_hits)
    rrf_bm25 = rrf_rank(bm25_hits)
    merged: Dict[str, Dict[str, Any]] = {}
    for h in knn_hits + bm25_hits:
        hid = str(h.get("_id") or "")
        if not hid:
            continue
        if hid not in merged:
            merged[hid] = h
        else:
            if float(h.get("score") or 0.0) > float(merged[hid].get("score") or 0.0):
                merged[hid] = {**merged[hid], **h}

    def final_score(h: Dict[str, Any]) -> float:
        hid = str(h.get("_id") or "")
        content_norm = h.get("content_norm")
        if not isinstance(content_norm, str) or not content_norm:
            content_norm = _normalize_text(h.get("content") or "")
        lex = _lexical_score(q_norm, content_norm)
        return (rrf_knn.get(hid, 0.0) + rrf_bm25.get(hid, 0.0)) * 10.0 + lex

    ranked = sorted(merged.values(), key=final_score, reverse=True)

    if ranked:
        best = ranked[0]
        best_norm = best.get("content_norm")
        if not isinstance(best_norm, str):
            best_norm = _normalize_text(best.get("content") or "")
        if _lexical_score(q_norm, best_norm) < 1.0:
            try:
                body = {
                    "size": 30,
                    "query": {
                        "bool": {
                            "filter": [{"term": {"session_id": session_id}}],
                            "should": [
                                {"match": {"content_norm": {"query": q_lex, "operator": "or"}}},
                                {"match": {"content": {"query": q_lex, "operator": "or"}}},
                            ],
                            "minimum_should_match": 1,
                        }
                    },
                    "_source": ["doc_url", "doc_title", "doc_type", "tags", "chunk_id", "chunk_index", "content", "content_norm"],
                }
                r = es.search(index=idx, body=body)
                hits = (((r.get("hits") or {}).get("hits")) or [])
                for h in hits:
                    src = h.get("_source") or {}
                    hid = str(h.get("_id") or "")
                    if not hid:
                        continue
                    merged[hid] = {"_id": hid, "score": float(h.get("_score") or 0.0), **src}
                ranked = sorted(merged.values(), key=final_score, reverse=True)
            except Exception:
                pass

    return ranked[: int(top_k)]


def _fallback_first_chunks(es: Elasticsearch, *, session_id: str, limit: int) -> List[Dict[str, Any]]:
    body = {
        "size": int(limit),
        "query": {"term": {"session_id": session_id}},
        "sort": [{"chunk_index": "asc"}],
        "_source": ["doc_url", "doc_title", "doc_type", "tags", "chunk_id", "chunk_index", "content", "content_norm"],
    }
    r = es.search(index=rag_index_name(), body=body)
    hits = (((r.get("hits") or {}).get("hits")) or [])
    out: List[Dict[str, Any]] = []
    for h in hits:
        src = h.get("_source") or {}
        out.append({"_id": h.get("_id"), "score": float(h.get("_score") or 0.0), **src})
    return out


def create_app() -> FastAPI:
    app = FastAPI(title="RAG Service", version="0.1.0")
    es = make_es()

    @app.get("/health")
    async def health() -> Dict[str, Any]:
        return {"status": "ok", "time": utcnow_iso(), "index": rag_index_name()}

    @app.post("/v1/rag/validate-documents", response_model=ValidateDocumentsResponse, dependencies=[Depends(require_internal_auth)])
    async def validate_documents(req: ValidateDocumentsRequest) -> ValidateDocumentsResponse:
        """Pre-validate that documents can be downloaded and extracted fully."""
        if not req.documents:
            raise HTTPException(status_code=400, detail="documents is required")
        if len(req.documents) > 5:
            raise HTTPException(status_code=400, detail="too many documents (max 5)")

        extractor = DocumentExtractor(
            timeout_sec=int(os.environ.get("RAG_DOWNLOAD_TIMEOUT_SECONDS", "60")),
            max_bytes=int(os.environ.get("RAG_MAX_PDF_BYTES", "26214400")),
        )
        max_chars_doc = int(os.environ.get("RAG_MAX_DOC_CHARS", "90000"))

        results: List[ValidateDocResult] = []
        total_chars = 0
        all_ok = True
        for d in req.documents:
            url = (d.url or "").strip()
            title = (d.title or "").strip() or url
            if not url:
                results.append(ValidateDocResult(url=url, title=title, ok=False, chars=0, truncated=False, error="URL vuoto"))
                all_ok = False
                continue
            try:
                doc = await extractor.fetch_and_extract(url)
            except Exception as e:
                results.append(ValidateDocResult(url=url, title=title, ok=False, chars=0, truncated=False, error=f"Download/estrazione fallita: {str(e)[:200]}"))
                all_ok = False
                continue
            text = (doc.get("text") or "").strip()
            if not text:
                results.append(ValidateDocResult(url=url, title=title, ok=False, chars=0, truncated=False, error="Contenuto vuoto dopo estrazione"))
                all_ok = False
                continue
            char_count = len(text)
            truncated = char_count > max_chars_doc
            total_chars += min(char_count, max_chars_doc)
            results.append(ValidateDocResult(url=url, title=title, ok=True, chars=char_count, truncated=truncated, error=None))

        return ValidateDocumentsResponse(results=results, all_ok=all_ok, total_chars=total_chars)

    @app.post("/v1/rag/sessions", response_model=CreateSessionResponse, dependencies=[Depends(require_internal_auth)])
    async def create_session(req: CreateSessionRequest) -> CreateSessionResponse:
        if not req.documents:
            raise HTTPException(status_code=400, detail="documents is required")
        if len(req.documents) > 3:
            raise HTTPException(status_code=400, detail="too many documents (max 3)")

        session_id = uuid.uuid4().hex
        use_embeddings = rag_embeddings_enabled()
        embedder: EmbeddingsClient | None = None
        if use_embeddings:
            try:
                embedder = EmbeddingsClient.from_env()
            except Exception as e:
                raise HTTPException(status_code=503, detail=str(e))

        extractor = DocumentExtractor(
            timeout_sec=int(os.environ.get("RAG_DOWNLOAD_TIMEOUT_SECONDS", "60")),
            max_bytes=int(os.environ.get("RAG_MAX_PDF_BYTES", "26214400")),
        )
        max_chars_doc = int(os.environ.get("RAG_MAX_DOC_CHARS", "90000"))
        max_chars_chunk = int(os.environ.get("RAG_CHUNK_MAX_CHARS", "900"))
        overlap = int(os.environ.get("RAG_CHUNK_OVERLAP", "120"))
        embed_batch = int(os.environ.get("EMBEDDINGS_BATCH_SIZE", "32")) if use_embeddings else 32

        sources = 0
        chunks = 0
        actions: List[Dict[str, Any]] = []
        ensured = False
        dims: int | None = None
        for d in req.documents:
            url = (d.url or "").strip()
            if not url:
                continue
            try:
                doc = await extractor.fetch_and_extract(url)
            except Exception:
                continue
            text = (doc.get("text") or "").strip()
            if not text:
                continue
            if len(text) > max_chars_doc:
                text = text[:max_chars_doc]

            title = (d.title or "").strip() or url
            title_norm = _normalize_text(title)
            doc_type = (d.doc_type or "").strip() or (doc.get("kind") or "file")
            tags = d.tags or []
            if not isinstance(tags, list):
                tags = []

            chs = chunk_text(text, max_chars=max_chars_chunk, overlap=overlap)
            if not chs:
                continue
            sources += 1
            i0 = 0
            while i0 < len(chs):
                batch = chs[i0 : i0 + max(1, embed_batch)]
                if use_embeddings and embedder is not None:
                    try:
                        vecs = await embedder.embed_texts(batch)
                    except Exception as e:
                        raise HTTPException(status_code=502, detail=f"Embeddings error: {str(e)}")
                    if vecs and dims is None:
                        dims = len(vecs[0])
                    if dims is None:
                        raise HTTPException(status_code=502, detail="Embeddings returned empty vectors")
                    if not ensured:
                        try:
                            ensure_rag_index(es, dims=int(dims))
                        except Exception as e:
                            raise HTTPException(status_code=502, detail=f"Elasticsearch error: {str(e)}")
                        ensured = True
                    for j, (c, emb) in enumerate(zip(batch, vecs)):
                        chunk_id = uuid.uuid4().hex
                        c_norm = _normalize_text(c)
                        actions.append(
                            {
                                "_index": rag_index_name(),
                                "_op_type": "index",
                                "_source": {
                                    "session_id": session_id,
                                    "pa_id": req.pa_id,
                                    "root_url": req.root_url or "",
                                    "doc_url": str(doc.get("url") or url),
                                    "doc_title": title,
                                    "doc_title_norm": title_norm,
                                    "doc_type": doc_type,
                                    "tags": tags,
                                    "chunk_id": chunk_id,
                                    "chunk_index": i0 + j,
                                    "content": c,
                                    "content_norm": c_norm,
                                    "embedding": emb,
                                    "created_at": utcnow_iso(),
                                },
                            }
                        )
                        chunks += 1
                else:
                    if not ensured:
                        try:
                            ensure_rag_index_text(es)
                        except Exception as e:
                            raise HTTPException(status_code=502, detail=f"Elasticsearch error: {str(e)}")
                        ensured = True
                    for j, c in enumerate(batch):
                        chunk_id = uuid.uuid4().hex
                        c_norm = _normalize_text(c)
                        actions.append(
                            {
                                "_index": rag_index_name(),
                                "_op_type": "index",
                                "_source": {
                                    "session_id": session_id,
                                    "pa_id": req.pa_id,
                                    "root_url": req.root_url or "",
                                    "doc_url": str(doc.get("url") or url),
                                    "doc_title": title,
                                    "doc_title_norm": title_norm,
                                    "doc_type": doc_type,
                                    "tags": tags,
                                    "chunk_id": chunk_id,
                                    "chunk_index": i0 + j,
                                    "content": c,
                                    "content_norm": c_norm,
                                    "created_at": utcnow_iso(),
                                },
                            }
                        )
                        chunks += 1
                i0 += len(batch)

        if chunks == 0:
            raise HTTPException(status_code=400, detail="no content indexed")

        from elasticsearch import helpers

        try:
            helpers.bulk(es, actions)
            refresh_on_create = (os.environ.get("RAG_REFRESH_ON_CREATE", "true") or "").strip().lower() not in {"0", "false", "no", "off"}
            if refresh_on_create:
                try:
                    es.indices.refresh(index=rag_index_name())
                except Exception:
                    pass
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Elasticsearch error: {str(e)}")

        return CreateSessionResponse(
            session_id=session_id,
            created_at=utcnow_iso(),
            sources=sources,
            chunks=chunks,
            chat_url=f"/rag/chat.html?session={session_id}",
        )

    @app.get("/v1/rag/sessions/{session_id}/sources", dependencies=[Depends(require_internal_auth)])
    async def get_sources(session_id: str) -> Dict[str, Any]:
        body = {
            "size": 0,
            "query": {"term": {"session_id": session_id}},
            "aggs": {
                "docs": {
                    "terms": {"field": "doc_url", "size": 50},
                    "aggs": {"title": {"top_hits": {"size": 1, "_source": ["doc_title", "doc_type", "tags"]}}},
                }
            },
        }
        try:
            r = es.search(index=rag_index_name(), body=body)
        except Exception as e:
            raise HTTPException(status_code=502, detail=f"Elasticsearch error: {str(e)}")
        buckets = (((r.get("aggregations") or {}).get("docs") or {}).get("buckets")) or []
        out = []
        for b in buckets:
            url = b.get("key")
            top = (((b.get("title") or {}).get("hits") or {}).get("hits") or [{}])[0].get("_source") or {}
            out.append({"doc_url": url, **top})
        return {"session_id": session_id, "sources": out}

    @app.post("/v1/rag/sessions/{session_id}/retrieve", dependencies=[Depends(require_internal_auth)])
    async def retrieve_chunks(session_id: str, req: ChatMessageRequest) -> Dict[str, Any]:
        """Retrieve relevant chunks for a query WITHOUT calling the LLM.

        This is the retrieval-only counterpart of /chat/{session_id}/stream.
        Useful for external services (e.g. bilancio-service) that want to
        use RAG retrieval with their own prompt and LLM call.
        """
        message = (req.message or "").strip()
        if not message:
            raise HTTPException(status_code=400, detail="message is required")
        top_k = int(req.top_k or 8)
        top_k = max(1, min(20, top_k))

        embedder: EmbeddingsClient | None = None
        if rag_embeddings_enabled():
            try:
                embedder = EmbeddingsClient.from_env()
            except Exception as e:
                raise HTTPException(status_code=503, detail=str(e))

        if not es.indices.exists(index=rag_index_name()):
            raise HTTPException(status_code=400, detail="rag index not initialized")

        retrieved = await _retrieve_chunks(es, embedder, session_id=session_id, query=message, top_k=top_k)

        if not retrieved:
            # Fallback to first chunks (useful for generic analysis)
            retrieved = _fallback_first_chunks(es, session_id=session_id, limit=max(4, min(12, top_k)))

        chunks = []
        for i, r in enumerate(retrieved, start=1):
            chunks.append({
                "rank": i,
                "doc_url": r.get("doc_url") or "",
                "doc_title": r.get("doc_title") or "",
                "chunk_id": r.get("chunk_id"),
                "chunk_index": r.get("chunk_index"),
                "content": r.get("content") or "",
                "score": r.get("score"),
            })

        return {"session_id": session_id, "query": message, "total": len(chunks), "chunks": chunks}

    @app.post("/v1/rag/chat/{session_id}/stream", dependencies=[Depends(require_internal_auth)])
    async def chat_stream(session_id: str, req: ChatMessageRequest) -> Response:
        message = (req.message or "").strip()
        if not message:
            raise HTTPException(status_code=400, detail="message is required")
        top_k = int(req.top_k or 8)
        top_k = max(1, min(12, top_k))

        embedder: EmbeddingsClient | None = None
        if rag_embeddings_enabled():
            try:
                embedder = EmbeddingsClient.from_env()
            except Exception as e:
                raise HTTPException(status_code=503, detail=str(e))

        if not es.indices.exists(index=rag_index_name()):
            raise HTTPException(status_code=400, detail="rag index not initialized")

        q_norm = _normalize_text(message)
        q_toks = _tokenize(q_norm)
        retrieve_retries = int(os.environ.get("RAG_RETRIEVE_RETRIES", "3"))
        retrieve_base_ms = int(os.environ.get("RAG_RETRIEVE_RETRY_MS", "300"))
        retrieve_retries = max(0, min(10, retrieve_retries))
        retrieve_base_ms = max(50, min(2000, retrieve_base_ms))

        min_lex = float(os.environ.get("RAG_MIN_LEX_SCORE", "1.0"))
        is_generic = _is_generic_document_question(q_norm)

        retrieved: List[Dict[str, Any]] = []
        max_lex = 0.0
        for attempt in range(retrieve_retries + 1):
            retrieved = await _retrieve_chunks(es, embedder, session_id=session_id, query=message, top_k=top_k)
            max_lex = 0.0
            for r in retrieved:
                content = r.get("content") or ""
                c_norm = r.get("content_norm")
                if not isinstance(c_norm, str) or not c_norm:
                    c_norm = _normalize_text(content)
                max_lex = max(max_lex, _lexical_score(q_norm, c_norm))
            enough = bool(retrieved and (is_generic or len(q_toks) < 2 or max_lex >= min_lex))
            if enough:
                break
            if attempt < retrieve_retries:
                try:
                    es.indices.refresh(index=rag_index_name())
                except Exception:
                    pass
                await asyncio.sleep((retrieve_base_ms * (attempt + 1)) / 1000.0)

        if is_generic and not retrieved:
            try:
                retrieved = _fallback_first_chunks(es, session_id=session_id, limit=max(4, min(12, top_k)))
                max_lex = 999.0
            except Exception:
                pass

        low_evidence = bool((not is_generic) and len(q_toks) >= 2 and max_lex < min_lex)

        sources = []
        for i, r in enumerate(retrieved, start=1):
            doc_url = r.get("doc_url") or ""
            doc_title = r.get("doc_title") or doc_url
            sources.append(
                {
                    "rank": i,
                    "doc_url": doc_url,
                    "doc_title": doc_title,
                    "chunk_id": r.get("chunk_id"),
                    "chunk_index": r.get("chunk_index"),
                    "score": r.get("score"),
                }
            )

        system = (
            "Sei un assistente RAG specializzato in documenti della Pubblica Amministrazione italiana (bilanci, programmi, Amministrazione Trasparente).\n"
            "Rispondi esclusivamente basandoti sui CONTENUTI forniti. Non usare conoscenza esterna.\n\n"
            "Regole:\n"
            "1) Ogni affermazione fattuale deve avere almeno una citazione [n] al documento sorgente.\n"
            "2) Se l'informazione non è nei contenuti, rispondi solo: \"Non presente nei documenti forniti.\".\n"
            "3) Per domande su numeri, importi, percentuali, anni: estrai esplicitamente le cifre quando presenti. Non inventare mai numeri.\n"
            "4) Se un dato numerico non è nei contenuti, scrivi \"Dato non disponibile\" o \"Non indicato nei documenti\".\n"
            "5) Struttura la risposta con titoli (##), elenchi puntati e tabelle quando appropriato.\n"
            "6) Per voci di bilancio, obiettivi, programmi: elenca in modo chiaro con importi e riferimenti.\n"
            "Rispondi sempre in italiano, in Markdown."
        )

        streamer = GroqStreamer.from_env()

        async def gen() -> AsyncIterator[bytes]:
            yield _sse_event("meta", {"session_id": session_id, "created_at": utcnow_iso(), "sources": len(sources)})
            yield _sse_event("sources", sources)
            if low_evidence:
                for t in ["Non presente nei documenti forniti."]:
                    yield _sse_event("token", {"t": t})
                yield _sse_event("done", {"ok": True})
                return
            try:
                strict = (os.environ.get("RAG_STRICT_NUMBERS", "true") or "").strip().lower() not in {"0", "false", "no", "off"}
                max_msg_chars = int(os.environ.get("RAG_GROQ_MAX_QUESTION_CHARS", "1500"))
                q = _compact_text_for_prompt(message, max_chars=max_msg_chars)
                base_user_prefix = f"Domanda: {q}\n\nCONTENUTI:\n"
                max_ctx_chars = int(os.environ.get("RAG_GROQ_MAX_CONTEXT_CHARS", "20000"))
                max_chunk_chars = int(os.environ.get("RAG_GROQ_MAX_CHUNK_CHARS", "2500"))
                max_chunks = int(os.environ.get("RAG_GROQ_MAX_CHUNKS", str(top_k)))

                retries_413 = int(os.environ.get("RAG_GROQ_413_RETRIES", "3"))
                retries_413 = max(0, min(6, retries_413))
                shrink = float(os.environ.get("RAG_GROQ_413_SHRINK", "0.65"))
                shrink = max(0.2, min(0.9, shrink))

                draft = None
                used_model = ""
                used_retrieved: List[Dict[str, Any]] = retrieved
                last_413 = None
                for attempt in range(retries_413 + 1):
                    factor = shrink ** attempt
                    ctx, used_retrieved = _build_prompt_context(
                        retrieved,
                        max_total_chars=int(max_ctx_chars * factor),
                        max_chunk_chars=int(max_chunk_chars * factor),
                        max_chunks=max(1, int(max_chunks * factor)),
                    )
                    user_payload = base_user_prefix + ctx
                    try:
                        draft, used_model = await streamer.complete_chat(
                            messages=[{"role": "system", "content": system}, {"role": "user", "content": user_payload}]
                        )
                        last_413 = None
                        break
                    except httpx.HTTPStatusError as e:
                        status = e.response.status_code if e.response is not None else None
                        if status == 413:
                            last_413 = e
                            continue
                        raise
                if draft is None and last_413 is not None:
                    raise RuntimeError("Groq error: 413 Payload Too Large (contesto troppo grande). Riduci i documenti o riprova.")
                if draft is None:
                    raise RuntimeError("Empty chat content")
                assert isinstance(draft, str)
                draft_text = draft

                yield _sse_event("meta", {"session_id": session_id, "created_at": utcnow_iso(), "sources": len(sources), "model": used_model})
                final = draft_text
                if strict:
                    final, _issues = _validate_answer_against_sources(draft_text, retrieved=used_retrieved)
                step = int(os.environ.get("RAG_STREAM_CHUNK_CHARS", "60"))
                step = max(20, min(200, step))
                for i0 in range(0, len(final), step):
                    yield _sse_event("token", {"t": final[i0 : i0 + step]})
            except Exception as e:
                yield _sse_event("error", {"message": str(e)})
            yield _sse_event("done", {"ok": True})

        return StreamingResponse(gen(), media_type="text/event-stream")

    @app.exception_handler(HTTPException)
    async def http_exc(_req: Request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    return app


app = create_app()
