"""Client HTTP per il servizio Crawl4AI."""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

import httpx
from loguru import logger


class Crawl4AIClient:
    """
    Client per le API REST di crawl4ai (unclecode/crawl4ai docker image).
    Endpoint utilizzati:
      POST /crawl  → crawl singolo/multiplo, restituisce markdown + html
      POST /md     → solo markdown (più leggero)
      GET  /health → healthcheck
    """

    def __init__(self, base_url: str, bearer_token: Optional[str] = None) -> None:
        self._base = base_url.rstrip("/")
        self._bearer = bearer_token

    def _headers(self) -> Dict[str, str]:
        h = {"Content-Type": "application/json"}
        if self._bearer:
            h["Authorization"] = f"Bearer {self._bearer}"
        return h

    async def crawl(
        self,
        url: str,
        word_count_threshold: int = 30,
        timeout: float = 30.0,
    ) -> Dict[str, Any]:
        """
        Crawla una singola URL e restituisce il risultato grezzo di crawl4ai.
        Il campo `markdown` nel risultato è un dict con chiave `raw_markdown`.
        """
        payload = {
            "urls": [url],
            "crawler_params": {
                "headless": True,
                "word_count_threshold": word_count_threshold,
            },
        }
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                f"{self._base}/crawl",
                headers=self._headers(),
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
            results = data.get("results", [])
            return results[0] if results else {}

    async def md(
        self,
        url: str,
        filter_type: str = "fit",
        timeout: float = 20.0,
    ) -> Dict[str, Any]:
        """
        Endpoint /md — restituisce solo markdown, più veloce di /crawl.
        filter_type: "raw" | "fit" | "bm25" | "llm"
        """
        payload = {"url": url, "f": filter_type, "c": "0"}
        async with httpx.AsyncClient(timeout=timeout) as client:
            resp = await client.post(
                f"{self._base}/md",
                headers=self._headers(),
                json=payload,
            )
            resp.raise_for_status()
            return resp.json()

    async def health(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                r = await client.get(f"{self._base}/health")
                return r.status_code == 200
        except Exception:
            return False

    @staticmethod
    def extract_markdown(result: Dict[str, Any]) -> str:
        """Estrae il testo markdown da un risultato /crawl o /md."""
        md = result.get("markdown") or result.get("content") or ""
        if isinstance(md, dict):
            # crawl4ai restituisce {raw_markdown, fit_markdown, ...}
            return md.get("fit_markdown") or md.get("raw_markdown") or ""
        return str(md)


def make_crawl4ai_client() -> Crawl4AIClient:
    base = os.environ.get("CRAWL4AI_BASE_URL", "http://crawl4ai-dev:11235")
    bearer = os.environ.get("CRAWL4AI_BEARER_TOKEN") or None
    return Crawl4AIClient(base, bearer)
