"""Orchestrator — coordina discover/enrich/classify tra microservizi."""
import os
import hashlib
import logging
from datetime import datetime, timezone
from typing import Optional
from urllib.parse import urlparse

import httpx

from .es_client import ESClient
from .job_manager import JobManager

logger = logging.getLogger(__name__)

CDX_SERVICE_URL = os.getenv("CDX_SERVICE_URL", "http://cdx-service:8003")
CRAWL_SERVICE_URL = os.getenv("CRAWL_SERVICE_URL", "http://crawl-service:8002")
METADATA_SERVICE_URL = os.getenv("METADATA_SERVICE_URL", "http://metadata-service:8004")
TREE_SERVICE_URL = os.getenv("TREE_SERVICE_URL", "http://tree-service:8009")


def _stable_id(collection_id: str, url: str) -> str:
    """Genera ID stabile per una URL entry."""
    raw = f"{collection_id}|{url}"
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


def _filename_from_url(url: str) -> tuple[str, str]:
    path = urlparse(url).path.rstrip("/")
    parts = path.split("/")
    name = parts[-1] if parts else ""
    ext = name.rsplit(".", 1)[-1].lower() if "." in name else ""
    return name, ext


def _build_parent_url(url: str, root_url: str) -> Optional[str]:
    """Calcola URL padre (directory) da un URL file."""
    parsed = urlparse(url)
    path = parsed.path.rstrip("/")
    parent_path = "/".join(path.split("/")[:-1])
    if not parent_path or parent_path == urlparse(root_url).path.rstrip("/"):
        return None
    return f"{parsed.scheme}://{parsed.netloc}{parent_path}/"


class Orchestrator:
    """Coordina il ciclo discover → enrich → classify."""

    def __init__(self, es: ESClient, job_manager: JobManager):
        self.es = es
        self.jobs = job_manager
        self._http = httpx.AsyncClient(timeout=120)

    async def close(self):
        await self._http.aclose()

    async def discover(self, collection_id: str, collection: dict) -> str:
        """Avvia discovery CDX o live per una collezione. Restituisce job_id."""
        config = collection.get("config", {})
        source = collection.get("source", "cdx")
        root_url = collection["root_url"]

        job_id = await self.jobs.create_job(
            job_type=f"{source}_discover",
            collection_id=collection_id,
        )

        try:
            await self.es.update_collection(collection_id, {"status": "discovering"})
            await self.jobs.update_progress(job_id, 10, "Avvio discovery...")

            if source == "cdx":
                entries = await self._discover_cdx(root_url, config, job_id)
            elif source == "live":
                entries = await self._discover_live(root_url, config, job_id)
            else:
                entries = []

            # Converti in URL entries e indicizza
            url_entries = []
            for i, entry in enumerate(entries):
                original_url = entry.get("original_url", "")
                filename, ext = _filename_from_url(original_url)

                url_entry = {
                    "id": _stable_id(collection_id, original_url),
                    "collection_id": collection_id,
                    "original_url": original_url,
                    "archive_url": entry.get("archive_url"),
                    "kind": "file",
                    "parent_url": _build_parent_url(original_url, root_url),
                    "depth": len(urlparse(original_url).path.strip("/").split("/")) - 1,
                    "filename": filename,
                    "extension": ext,
                    "cdx_metadata": {
                        "timestamp": entry.get("timestamp"),
                        "mimetype": entry.get("mimetype"),
                        "statuscode": entry.get("statuscode"),
                        "digest": entry.get("digest"),
                        "length": entry.get("length", 0),
                    },
                    "http_metadata": None,
                    "file_metadata": None,
                    "structure_metadata": None,
                    "user_metadata": None,
                    "enrichment_status": {
                        "cdx": "done",
                        "http": "pending",
                        "file": "pending",
                        "structure": "pending",
                    },
                    "discovered_at": datetime.now(timezone.utc).isoformat(),
                    "job_id": job_id,
                }
                url_entries.append(url_entry)

            # Bulk index
            await self.jobs.update_progress(job_id, 70, f"Indicizzazione {len(url_entries)} URL entries...")
            await self.es.bulk_index_entries(url_entries)

            # Aggiorna statistiche collezione
            stats = await self.es.get_collection_stats(collection_id)
            await self.es.update_collection(collection_id, {
                "status": "discovered",
                "stats": stats,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })

            await self.jobs.complete_job(job_id, total=len(url_entries))
            return job_id

        except Exception as e:
            logger.error(f"Discovery failed: {e}")
            await self.jobs.fail_job(job_id, str(e))
            await self.es.update_collection(collection_id, {"status": "error"})
            raise

    async def _discover_cdx(self, root_url: str, config: dict, job_id: str) -> list[dict]:
        """Chiama cdx-service per discovery."""
        payload = {
            "url": root_url,
            "file_types": config.get("file_types", ["pdf"]),
            "scan_mode": config.get("scan_mode", "path"),
            "limit": config.get("url_limit", 500),
            "start_date": config.get("date_from"),
            "end_date": config.get("date_to"),
        }
        resp = await self._http.post(f"{CDX_SERVICE_URL}/api/discover", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data.get("entries", [])

    async def _discover_live(self, root_url: str, config: dict, job_id: str) -> list[dict]:
        """Chiama crawl-service per discovery live."""
        payload = {
            "url": root_url,
            "max_depth": 5,
            "file_types": config.get("file_types", ["pdf"]),
            "limit": config.get("url_limit", 500),
        }
        resp = await self._http.post(f"{CRAWL_SERVICE_URL}/api/crawl", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data.get("entries", [])

    async def enrich(self, collection_id: str, level: str = "http") -> str:
        """Avvia enrichment metadati per una collezione."""
        job_id = await self.jobs.create_job(
            job_type=f"{level}_enrich",
            collection_id=collection_id,
        )

        try:
            await self.es.update_collection(collection_id, {"status": "enriching"})

            # Carica tutte le URL entries
            result = await self.es.search_entries(collection_id, size=5000)
            entries = result["entries"]
            total = len(entries)

            # Batch da 10
            batch_size = 10
            for i in range(0, total, batch_size):
                batch = entries[i:i + batch_size]
                progress = int((i / total) * 100) if total > 0 else 0
                await self.jobs.update_progress(job_id, progress, f"Enrichment {i}/{total}")

                if level in ("http", "full"):
                    await self._enrich_http_batch(batch)
                if level == "full":
                    await self._enrich_file_batch(batch)

            # Aggiorna stats
            stats = await self.es.get_collection_stats(collection_id)
            await self.es.update_collection(collection_id, {
                "status": "enriched",
                "stats": stats,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })

            await self.jobs.complete_job(job_id, total=total)
            return job_id

        except Exception as e:
            logger.error(f"Enrichment failed: {e}")
            await self.jobs.fail_job(job_id, str(e))
            raise

    async def _enrich_http_batch(self, entries: list[dict]):
        """Chiama metadata-service per enrichment HTTP."""
        payload = {
            "entries": [
                {"url": e["original_url"], "archive_url": e.get("archive_url")}
                for e in entries
            ]
        }
        resp = await self._http.post(f"{METADATA_SERVICE_URL}/api/enrich/http", json=payload)
        if resp.status_code == 200:
            results = resp.json().get("results", [])
            updates = []
            for r in results:
                entry_id = None
                for e in entries:
                    if e["original_url"] == r["url"]:
                        entry_id = e["id"]
                        break
                if entry_id and r.get("http_metadata"):
                    updates.append((entry_id, {
                        "http_metadata": r["http_metadata"],
                        "enrichment_status.http": "done",
                    }))
            await self.es.bulk_update_entries(updates)

    async def _enrich_file_batch(self, entries: list[dict]):
        """Chiama metadata-service per enrichment file."""
        payload = {
            "entries": [
                {
                    "url": e["original_url"],
                    "archive_url": e.get("archive_url"),
                    "mimetype": (e.get("cdx_metadata") or {}).get("mimetype"),
                }
                for e in entries
            ]
        }
        resp = await self._http.post(f"{METADATA_SERVICE_URL}/api/enrich/file", json=payload)
        if resp.status_code == 200:
            results = resp.json().get("results", [])
            updates = []
            for r in results:
                entry_id = None
                for e in entries:
                    if e["original_url"] == r["url"]:
                        entry_id = e["id"]
                        break
                if entry_id and r.get("file_metadata"):
                    updates.append((entry_id, {
                        "file_metadata": r["file_metadata"],
                        "enrichment_status.file": "done",
                    }))
            await self.es.bulk_update_entries(updates)

    async def classify(self, collection_id: str) -> str:
        """Avvia classificazione d.lgs. 33/2013 per una collezione."""
        job_id = await self.jobs.create_job(
            job_type="classify",
            collection_id=collection_id,
        )

        try:
            await self.es.update_collection(collection_id, {"status": "classifying"})

            result = await self.es.search_entries(collection_id, size=5000)
            entries = result["entries"]

            # Prepara dati per tree-service
            classify_payload = {
                "entries": [
                    {
                        "url": e["original_url"],
                        "title": e.get("filename", ""),
                        "path_text": urlparse(e["original_url"]).path,
                    }
                    for e in entries
                ]
            }

            resp = await self._http.post(
                f"{TREE_SERVICE_URL}/api/classify",
                json=classify_payload,
            )

            if resp.status_code == 200:
                classifications = resp.json().get("results", [])
                updates = []
                for cls in classifications:
                    entry_id = None
                    for e in entries:
                        if e["original_url"] == cls.get("url"):
                            entry_id = e["id"]
                            break
                    if entry_id:
                        updates.append((entry_id, {
                            "structure_metadata": {
                                "at_section_l1": cls.get("at_section_l1"),
                                "at_section_l2": cls.get("at_section_l2"),
                                "confidence": cls.get("confidence", 0),
                                "match_method": cls.get("match_method", ""),
                                "path_text": cls.get("path_text", ""),
                            },
                            "enrichment_status.structure": "done",
                        }))
                await self.es.bulk_update_entries(updates)

            stats = await self.es.get_collection_stats(collection_id)
            await self.es.update_collection(collection_id, {
                "status": "ready",
                "stats": stats,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })

            await self.jobs.complete_job(job_id, total=len(entries))
            return job_id

        except Exception as e:
            logger.error(f"Classification failed: {e}")
            await self.jobs.fail_job(job_id, str(e))
            raise

    async def build_tree(self, collection_id: str) -> dict:
        """Costruisce albero AT dalla classificazione."""
        result = await self.es.search_entries(collection_id, size=5000)
        entries = result["entries"]

        payload = {
            "entries": [
                {
                    "url": e["original_url"],
                    "at_section_l1": (e.get("structure_metadata") or {}).get("at_section_l1"),
                    "at_section_l2": (e.get("structure_metadata") or {}).get("at_section_l2"),
                    "kind": e.get("kind", "file"),
                    "parent_url": e.get("parent_url"),
                    "filename": e.get("filename"),
                    "extension": e.get("extension"),
                    "size": (e.get("cdx_metadata") or {}).get("length", 0),
                    "timestamp": (e.get("cdx_metadata") or {}).get("timestamp"),
                }
                for e in entries
            ]
        }

        resp = await self._http.post(f"{TREE_SERVICE_URL}/api/build-tree", json=payload)
        if resp.status_code == 200:
            return resp.json()
        return {"tree": [], "error": "Tree build failed"}
