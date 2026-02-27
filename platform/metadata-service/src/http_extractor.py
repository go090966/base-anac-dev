"""HTTP metadata extractor via HEAD requests."""
import logging
import os
import asyncio
from typing import Optional
from urllib.parse import urlparse, unquote

import httpx

logger = logging.getLogger(__name__)


class HttpExtractor:
    """Estrae metadati HTTP tramite HEAD request."""

    def __init__(self):
        self._http = httpx.AsyncClient(
            timeout=20,
            follow_redirects=True,
            verify=False,
            headers={"User-Agent": "PT-Transparency-Platform/1.0"},
        )
        self._delay = float(os.getenv("RATE_LIMIT_DELAY", "5.0"))
        self._lock = asyncio.Lock()
        self._last_request = 0.0

    async def close(self):
        await self._http.aclose()

    async def extract(self, url: str) -> Optional[dict]:
        """
        Esegue HEAD request ed estrae metadati.

        Returns:
            Dict con content_type, content_length, last_modified, server, resolved_filename
        """
        import time
        async with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_request
            if elapsed < self._delay:
                await asyncio.sleep(self._delay - elapsed)
            self._last_request = time.monotonic()

        try:
            resp = await self._http.head(url)

            headers = resp.headers
            content_type = headers.get("content-type", "").split(";")[0].strip()
            content_length = None
            try:
                content_length = int(headers.get("content-length", 0))
            except (ValueError, TypeError):
                pass

            # Resolve filename
            filename = self._resolve_filename(url, headers)

            return {
                "content_type": content_type or None,
                "content_length": content_length,
                "last_modified": headers.get("last-modified"),
                "server": headers.get("server"),
                "resolved_filename": filename,
            }

        except Exception as e:
            logger.warning(f"HTTP extract failed for {url}: {e}")
            return None

    def _resolve_filename(self, url: str, headers: dict) -> Optional[str]:
        """Risolvi il nome del file dall'header Content-Disposition o dall'URL."""
        # 1. Prova Content-Disposition
        cd = headers.get("content-disposition", "")
        if "filename=" in cd:
            parts = cd.split("filename=")
            if len(parts) > 1:
                filename = parts[1].strip().strip('"').strip("'")
                if filename:
                    return unquote(filename)

        # 2. Fallback: prendi dall'URL
        path = urlparse(url).path
        parts = path.rstrip("/").split("/")
        if parts:
            name = unquote(parts[-1])
            if "." in name:
                return name

        return None
