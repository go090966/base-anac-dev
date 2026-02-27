"""Client per Wayback Machine CDX API."""
import logging
import re
from collections import defaultdict
from typing import Optional
from urllib.parse import urlparse, quote

import httpx

from .rate_limiter import RateLimiter
from .models import CdxEntry, DiscoverResponse, AvailabilityResponse

logger = logging.getLogger(__name__)

CDX_API_URL = "https://web.archive.org/cdx/search/cdx"
AVAILABILITY_API_URL = "https://archive.org/wayback/available"
WAYBACK_BASE = "https://web.archive.org/web"

MIME_MAP = {
    "pdf":  ["application/pdf"],
    "docx": ["application/vnd.openxmlformats-officedocument.wordprocessingml.document"],
    "xlsx": ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"],
    "pptx": ["application/vnd.openxmlformats-officedocument.presentationml.presentation"],
    "csv":  ["text/csv"],
    "zip":  ["application/zip"],
    "xml":  ["application/xml", "text/xml"],
    "json": ["application/json"],
    "doc":  ["application/msword"],
    "xls":  ["application/vnd.ms-excel"],
}


def _filename_from_url(url: str) -> tuple[str, str]:
    """Estrai filename e extension da un URL."""
    path = urlparse(url).path
    parts = path.rstrip("/").split("/")
    name = parts[-1] if parts else ""
    ext = ""
    if "." in name:
        ext = name.rsplit(".", 1)[-1].lower()
    return name, ext


class CdxClient:
    """Client per interrogare la CDX API della Wayback Machine."""

    def __init__(self):
        self.rate_limiter = RateLimiter()
        self._http = httpx.AsyncClient(
            timeout=60,
            follow_redirects=True,
            headers={"User-Agent": "PT-Transparency-Platform/1.0"},
        )

    async def close(self):
        await self._http.aclose()

    async def discover(
        self,
        url: str,
        file_types: list[str],
        scan_mode: str = "path",
        limit: int = 500,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
    ) -> DiscoverResponse:
        """
        Scopri file archiviati tramite CDX API.

        Args:
            url: URL base (es. https://example.com/amministrazione-trasparente)
            file_types: Lista estensioni (es. ["pdf", "docx"])
            scan_mode: "path" = solo sotto il path, "domain" = intero dominio
            limit: Numero massimo di risultati
            start_date: Data inizio (YYYY-MM-DD)
            end_date: Data fine (YYYY-MM-DD)
        """
        # Fai una query CDX per ogni tipo file
        all_entries: dict[str, CdxEntry] = {}
        mime_stats = defaultdict(int)

        for file_type in file_types:
            mimes = MIME_MAP.get(file_type.lower(), [])
            for mime in mimes:
                entries = await self._query_cdx(
                    url=url,
                    mimetype=mime,
                    scan_mode=scan_mode,
                    start_date=start_date,
                    end_date=end_date,
                )
                for entry in entries:
                    # Deduplica per URL originale (mantieni più recente)
                    key = entry.original_url
                    if key not in all_entries or entry.timestamp > all_entries[key].timestamp:
                        all_entries[key] = entry
                        mime_stats[file_type] += 1

                if len(all_entries) >= limit:
                    break
            if len(all_entries) >= limit:
                break

        # Tronca al limite
        entries_list = list(all_entries.values())[:limit]

        # Aggiorna le statistiche
        real_stats = defaultdict(int)
        total_size = 0
        for e in entries_list:
            ext = e.extension or "unknown"
            real_stats[ext] += 1
            total_size += e.length

        return DiscoverResponse(
            url=url,
            total=len(entries_list),
            entries=entries_list,
            stats={
                "by_type": dict(real_stats),
                "total_size_bytes": total_size,
            },
        )

    async def _query_cdx(
        self,
        url: str,
        mimetype: str,
        scan_mode: str,
        start_date: Optional[str],
        end_date: Optional[str],
    ) -> list[CdxEntry]:
        """Query singola alla CDX API con rate limiting."""
        await self.rate_limiter.acquire()

        params = {
            "url": url + ("/*" if scan_mode == "path" else ""),
            "output": "json",
            "fl": "urlkey,timestamp,original,mimetype,statuscode,digest,length",
            "filter": f"mimetype:{mimetype}",
            "collapse": "urlkey",  # deduplica per URL
            "limit": "1000",
        }

        if scan_mode == "domain":
            params["matchType"] = "domain"
        else:
            params["matchType"] = "prefix"

        if start_date:
            params["from"] = start_date.replace("-", "")
        if end_date:
            params["to"] = end_date.replace("-", "")

        try:
            logger.info(f"CDX query: {url} mimetype={mimetype}")
            resp = await self._http.get(CDX_API_URL, params=params)

            if resp.status_code != 200:
                logger.warning(f"CDX API returned {resp.status_code}")
                return []

            data = resp.json()
            if not data or len(data) < 2:
                return []

            # Prima riga = intestazioni, resto = dati
            headers = data[0]
            entries = []
            for row in data[1:]:
                record = dict(zip(headers, row))
                original_url = record.get("original", "")
                timestamp = record.get("timestamp", "")
                filename, extension = _filename_from_url(original_url)

                length = 0
                try:
                    length = int(record.get("length", 0))
                except (ValueError, TypeError):
                    pass

                archive_url = f"{WAYBACK_BASE}/{timestamp}/{original_url}"

                entries.append(CdxEntry(
                    original_url=original_url,
                    archive_url=archive_url,
                    timestamp=timestamp,
                    mimetype=record.get("mimetype", ""),
                    statuscode=record.get("statuscode", ""),
                    digest=record.get("digest", ""),
                    length=length,
                    filename=filename,
                    extension=extension,
                ))

            logger.info(f"CDX query returned {len(entries)} entries")
            return entries

        except httpx.HTTPError as e:
            logger.error(f"CDX query failed: {e}")
            return []

    async def check_availability(self, url: str) -> AvailabilityResponse:
        """Verifica se un URL è archiviato sulla Wayback Machine."""
        await self.rate_limiter.acquire()

        try:
            resp = await self._http.get(
                AVAILABILITY_API_URL,
                params={"url": url},
            )
            data = resp.json()
            snapshot = data.get("archived_snapshots", {}).get("closest", {})

            if snapshot and snapshot.get("available"):
                return AvailabilityResponse(
                    url=url,
                    available=True,
                    archive_url=snapshot.get("url"),
                    timestamp=snapshot.get("timestamp"),
                )

            return AvailabilityResponse(url=url, available=False)

        except Exception as e:
            logger.error(f"Availability check failed: {e}")
            return AvailabilityResponse(url=url, available=False)

    async def get_snapshots(self, url: str, limit: int = 20) -> list[dict]:
        """Lista snapshot CDX per un URL."""
        await self.rate_limiter.acquire()

        try:
            params = {
                "url": url,
                "output": "json",
                "fl": "timestamp,original,statuscode,digest,length",
                "limit": str(limit),
            }
            resp = await self._http.get(CDX_API_URL, params=params)
            data = resp.json()

            if not data or len(data) < 2:
                return []

            headers = data[0]
            return [dict(zip(headers, row)) for row in data[1:]]

        except Exception as e:
            logger.error(f"Snapshots query failed: {e}")
            return []
