from __future__ import annotations

import os
from typing import Any, Dict, Optional

import httpx


class Crawl4aiClient:
    def __init__(self, base_url: str, bearer_token: str | None = None) -> None:
        self._base_url = base_url.rstrip("/")
        self._bearer = bearer_token

    def _headers(self) -> Dict[str, str]:
        h = {
            "Content-Type": "application/json",
            "User-Agent": os.environ.get(
                "TREE_HTTP_USER_AGENT",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36",
            ),
        }
        if self._bearer:
            h["Authorization"] = f"Bearer {self._bearer}"
        return h

    async def md(self, url: str, timeout_ms: int) -> Dict[str, Any]:
        payload = {"url": url, "f": "fit", "c": "0"}
        async with httpx.AsyncClient(timeout=timeout_ms / 1000) as client:
            r = await client.post(f"{self._base_url}/md", headers=self._headers(), json=payload)
            r.raise_for_status()
            return r.json()

    async def md_with_filter(self, url: str, timeout_ms: int, filter_type: str) -> Dict[str, Any]:
        payload = {"url": url, "f": filter_type, "c": "0"}
        async with httpx.AsyncClient(timeout=timeout_ms / 1000) as client:
            r = await client.post(f"{self._base_url}/md", headers=self._headers(), json=payload)
            r.raise_for_status()
            return r.json()

    async def html(self, url: str, timeout_ms: int) -> Dict[str, Any]:
        payload = {"url": url}
        async with httpx.AsyncClient(timeout=timeout_ms / 1000) as client:
            r = await client.post(f"{self._base_url}/html", headers=self._headers(), json=payload)
            r.raise_for_status()
            return r.json()

    async def health(self, timeout_ms: int = 2500) -> bool:
        async with httpx.AsyncClient(timeout=timeout_ms / 1000) as client:
            r = await client.get(f"{self._base_url}/health")
            return r.status_code == 200


def make_crawl4ai_client() -> Crawl4aiClient:
    base = os.environ.get("CRAWL4AI_BASE_URL", "http://crawl4ai:11235")
    bearer = os.environ.get("CRAWL4AI_BEARER_TOKEN") or None
    return Crawl4aiClient(base, bearer)
