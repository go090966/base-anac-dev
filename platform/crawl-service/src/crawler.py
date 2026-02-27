"""Crawler BFS — esplora siti live per trovare file di trasparenza."""
import asyncio
import logging
import mimetypes
import os
import re
from typing import Optional
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

CRAWL4AI_URL = os.getenv("CRAWL4AI_URL", "http://crawl4ai:11235")

FILE_EXT_MAP = {
    "pdf": "application/pdf",
    "doc": "application/msword",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xls": "application/vnd.ms-excel",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "csv": "text/csv",
    "xml": "application/xml",
    "json": "application/json",
    "zip": "application/zip",
    "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
}

# Rate limit: max 2 richieste/sec per dominio
RATE_LIMIT_DELAY = 0.5


class BFSCrawler:
    """Crawler BFS per esplorazione siti live."""

    def __init__(self, file_types: list[str], max_depth: int = 5, limit: int = 500):
        self.file_types = file_types
        self.file_extensions = set(f".{ft}" for ft in file_types)
        self.max_depth = max_depth
        self.limit = limit
        self.visited: set[str] = set()
        self.found: list[dict] = []
        self._http = httpx.AsyncClient(
            timeout=30,
            follow_redirects=True,
            headers={"User-Agent": "ANAC-TransparencyBot/1.0"},
        )

    async def close(self):
        await self._http.aclose()

    async def crawl(self, start_url: str) -> list[dict]:
        """Esegue crawl BFS partendo da start_url."""
        parsed = urlparse(start_url)
        self.base_domain = parsed.netloc
        self.base_scheme = parsed.scheme

        queue: list[tuple[str, int]] = [(start_url, 0)]

        while queue and len(self.found) < self.limit:
            url, depth = queue.pop(0)

            if url in self.visited or depth > self.max_depth:
                continue
            self.visited.add(url)

            try:
                await asyncio.sleep(RATE_LIMIT_DELAY)
                links, files = await self._process_page(url, depth)

                self.found.extend(files)

                # Aggiunge link interni alla coda
                for link_url in links:
                    if link_url not in self.visited and len(self.found) < self.limit:
                        queue.append((link_url, depth + 1))

            except Exception as e:
                logger.debug(f"Error crawling {url}: {e}")
                continue

        return self.found[:self.limit]

    async def _process_page(self, url: str, depth: int) -> tuple[list[str], list[dict]]:
        """Processa una pagina HTML: estrae link e file."""
        links = []
        files = []

        try:
            # Prova prima con crawl4ai se disponibile
            page_content = await self._fetch_page(url)
            if not page_content:
                return links, files

            soup = BeautifulSoup(page_content, "lxml")

            for a_tag in soup.find_all("a", href=True):
                href = a_tag["href"].strip()
                full_url = urljoin(url, href)
                parsed = urlparse(full_url)

                # Rimuovi fragment
                clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
                if parsed.query:
                    clean_url += f"?{parsed.query}"

                # Solo stesso dominio
                if parsed.netloc != self.base_domain:
                    continue

                # File?
                ext = self._get_extension(parsed.path)
                if ext in self.file_extensions:
                    mime = FILE_EXT_MAP.get(ext.lstrip("."), "")
                    files.append({
                        "original_url": clean_url,
                        "archive_url": None,
                        "mimetype": mime,
                        "statuscode": 200,
                        "timestamp": None,
                        "depth": depth,
                    })
                elif self._is_html_url(parsed.path):
                    links.append(clean_url)

        except Exception as e:
            logger.debug(f"Error processing {url}: {e}")

        return links, files

    async def _fetch_page(self, url: str) -> Optional[str]:
        """Scarica pagina HTML, prova crawl4ai prima, fallback su httpx."""
        # Prova crawl4ai per pagine JS-rendered
        try:
            resp = await self._http.post(
                f"{CRAWL4AI_URL}/crawl",
                json={"urls": [url], "word_count_threshold": 0},
                timeout=30,
            )
            if resp.status_code == 200:
                data = resp.json()
                results = data.get("results", [])
                if results and results[0].get("html"):
                    return results[0]["html"]
        except Exception:
            pass

        # Fallback: fetch diretto
        try:
            resp = await self._http.get(url)
            content_type = resp.headers.get("content-type", "")
            if "text/html" in content_type:
                return resp.text
        except Exception:
            pass

        return None

    @staticmethod
    def _get_extension(path: str) -> str:
        path_clean = path.split("?")[0].split("#")[0]
        if "." in path_clean.split("/")[-1]:
            return "." + path_clean.rsplit(".", 1)[-1].lower()
        return ""

    @staticmethod
    def _is_html_url(path: str) -> bool:
        ext = path.rsplit(".", 1)[-1].lower() if "." in path.split("/")[-1] else ""
        if ext and ext not in ("html", "htm", "php", "asp", "aspx", "jsp"):
            return False
        return True
