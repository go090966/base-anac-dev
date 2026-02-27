from __future__ import annotations

import io
import os
import zipfile
from typing import Any, Dict, Tuple

import httpx
from pypdf import PdfReader
import importlib


class DocumentExtractor:
    def __init__(self, *, timeout_sec: int, max_bytes: int) -> None:
        self._timeout = max(1, int(timeout_sec))
        self._max_bytes = max(1, int(max_bytes))

    async def _fetch_bytes(self, url: str) -> Tuple[str, bytes, str]:
        async with httpx.AsyncClient(timeout=self._timeout, follow_redirects=True) as client:
            r = await client.get(url)
            r.raise_for_status()
            content = r.content or b""
            if len(content) > self._max_bytes:
                raise ValueError("file_too_large")
            content_type = (r.headers.get("content-type") or "").split(";")[0].strip().lower()
            return str(r.url), content, content_type

    def _extract_pdf_text(self, data: bytes) -> str:
        reader = PdfReader(io.BytesIO(data))
        parts: list[str] = []
        for page in reader.pages:
            try:
                t = page.extract_text() or ""
            except Exception:
                t = ""
            t = t.strip()
            if t:
                parts.append(t)
        return "\n\n".join(parts).strip()

    def _extract_docx_text(self, data: bytes) -> str:
        docx = importlib.import_module("docx")
        doc = docx.Document(io.BytesIO(data))
        parts: list[str] = []
        for p in doc.paragraphs:
            t = (p.text or "").strip()
            if t:
                parts.append(t)
        return "\n".join(parts).strip()

    def _extract_xlsx_text(self, data: bytes) -> str:
        openpyxl = importlib.import_module("openpyxl")
        wb = openpyxl.load_workbook(io.BytesIO(data), data_only=True, read_only=True)
        parts: list[str] = []
        for ws in wb.worksheets[:3]:
            parts.append(f"[{ws.title}]")
            rows = 0
            for row in ws.iter_rows(values_only=True):
                if rows >= 200:
                    break
                vals = []
                for v in row[:20]:
                    if v is None:
                        continue
                    s = str(v).strip()
                    if s:
                        vals.append(s)
                if vals:
                    parts.append(" | ".join(vals))
                    rows += 1
        return "\n".join(parts).strip()

    def _extract_from_zip(self, data: bytes) -> Tuple[str, str]:
        """Estrae il primo PDF dallo ZIP e ne restituisce il testo. Ritorna (text, kind)."""
        with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
            pdf_names = [n for n in zf.namelist() if n.lower().endswith(".pdf")]
            if not pdf_names:
                return "", "zip"
            first_pdf = pdf_names[0]
            with zf.open(first_pdf) as f:
                pdf_bytes = f.read()
        return self._extract_pdf_text(pdf_bytes), "pdf"

    def _extract_xls_text(self, data: bytes) -> str:
        xlrd = importlib.import_module("xlrd")
        book = xlrd.open_workbook(file_contents=data)
        parts: list[str] = []
        for i in range(min(3, book.nsheets)):
            sh = book.sheet_by_index(i)
            parts.append(f"[{sh.name}]")
            for r in range(min(200, sh.nrows)):
                vals = []
                for c in range(min(20, sh.ncols)):
                    v = sh.cell_value(r, c)
                    if v is None:
                        continue
                    s = str(v).strip()
                    if s:
                        vals.append(s)
                if vals:
                    parts.append(" | ".join(vals))
        return "\n".join(parts).strip()

    def extract_from_bytes(self, *, data: bytes, filename: str = "", content_type: str = "") -> Dict[str, Any]:
        kind = "file"
        text = ""
        low = (filename or "").lower()
        ct = (content_type or "").split(";")[0].strip().lower()
        if ct == "application/pdf" or low.endswith(".pdf"):
            kind = "pdf"
            text = self._extract_pdf_text(data)
        elif ct == "application/vnd.openxmlformats-officedocument.wordprocessingml.document" or low.endswith(".docx"):
            kind = "docx"
            try:
                text = self._extract_docx_text(data)
            except Exception:
                text = ""
        elif ct == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" or low.endswith(".xlsx"):
            kind = "xlsx"
            try:
                text = self._extract_xlsx_text(data)
            except Exception:
                text = ""
        elif ct == "application/vnd.ms-excel" or low.endswith(".xls"):
            kind = "xls"
            try:
                text = self._extract_xls_text(data)
            except Exception:
                text = ""
        elif ct == "application/zip" or low.endswith(".zip"):
            try:
                text, kind = self._extract_from_zip(data)
            except Exception:
                text = ""
                kind = "zip"
        else:
            try:
                text = data.decode("utf-8", errors="replace")
            except Exception:
                text = ""
        if len(text) > 200000:
            text = text[:200000]
        return {"url": "", "kind": kind, "content_type": ct, "text": text, "meta": {}}

    async def fetch_and_extract(self, url: str) -> Dict[str, Any]:
        u = (url or "").strip()
        if not u:
            raise ValueError("missing_url")
        final_url, data, content_type = await self._fetch_bytes(u)
        kind = "file"
        text = ""
        low = final_url.lower()
        if content_type == "application/pdf" or low.endswith(".pdf"):
            kind = "pdf"
            text = self._extract_pdf_text(data)
        elif content_type in {"application/vnd.openxmlformats-officedocument.wordprocessingml.document"} or low.endswith(".docx"):
            kind = "docx"
            try:
                text = self._extract_docx_text(data)
            except Exception:
                text = ""
        elif content_type in {"application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"} or low.endswith(".xlsx"):
            kind = "xlsx"
            try:
                text = self._extract_xlsx_text(data)
            except Exception:
                text = ""
        elif content_type in {"application/vnd.ms-excel"} or low.endswith(".xls"):
            kind = "xls"
            try:
                text = self._extract_xls_text(data)
            except Exception:
                text = ""
        elif content_type == "application/zip" or low.endswith(".zip"):
            try:
                text, kind = self._extract_from_zip(data)
            except Exception:
                text = ""
                kind = "zip"
        else:
            try:
                text = data.decode("utf-8", errors="replace")
            except Exception:
                text = ""
        if len(text) > 200000:
            text = text[:200000]
        return {"url": final_url, "kind": kind, "content_type": content_type, "text": text, "meta": {}}


class GroqClient:
    def __init__(self, *, api_key: str, base_url: str, model: str, timeout_sec: int) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._timeout = max(5, int(timeout_sec))

    @staticmethod
    def from_env(api_key: str) -> "GroqClient":
        base_url = (os.environ.get("GROQ_API_BASE_URL") or "https://api.groq.com/openai/v1").strip()
        model = (os.environ.get("GROQ_MODEL") or "llama-3.3-70b-versatile").strip()
        timeout_sec = int(os.environ.get("GROQ_TIMEOUT_SEC") or "120")
        return GroqClient(api_key=api_key, base_url=base_url, model=model, timeout_sec=timeout_sec)

    async def chat_completion(self, *, prompt: str, max_tokens: int) -> tuple[str, Dict[str, Any]]:
        headers = {"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"}
        payload: Dict[str, Any] = {
            "model": self._model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2,
            "max_tokens": int(max_tokens),
            "stream": False,
        }
        async with httpx.AsyncClient(timeout=self._timeout) as client:
            r = await client.post(f"{self._base_url}/chat/completions", json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()
        choices = data.get("choices") or []
        if not choices or not isinstance(choices[0], dict):
            raise RuntimeError("empty_completion")
        msg = (choices[0].get("message") or {})
        content = msg.get("content")
        if not isinstance(content, str):
            content = ""
        meta = {"model": data.get("model"), "usage": data.get("usage")}
        return content.strip(), meta
