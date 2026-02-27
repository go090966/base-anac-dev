"""Merge Engine — unisce risultati CDX e live."""
import hashlib
import logging
from datetime import datetime, timezone
from urllib.parse import urlparse

from .es_client import ESClient

logger = logging.getLogger(__name__)


def _stable_id(collection_id: str, url: str) -> str:
    raw = f"{collection_id}|{url}"
    return hashlib.sha256(raw.encode()).hexdigest()[:24]


class MergeEngine:
    """Unisce URL entries da fonti CDX e live in una collezione."""

    def __init__(self, es: ESClient):
        self.es = es

    async def merge(
        self,
        target_collection_id: str,
        source_collection_ids: list[str],
        strategy: str = "prefer_live",
    ) -> dict:
        """
        Mergia URL entries da multiple collezioni nella target.

        Strategie:
        - prefer_live: se un URL esiste in live e CDX, tieni la versione live
        - prefer_cdx: se un URL esiste in live e CDX, tieni la versione CDX
        - union: tieni tutti gli entries unici per URL
        """
        all_entries: dict[str, dict] = {}  # url -> entry
        source_counts = {}

        for src_id in source_collection_ids:
            result = await self.es.search_entries(src_id, size=10000)
            entries = result.get("entries", [])
            source_counts[src_id] = len(entries)

            for entry in entries:
                url = entry["original_url"]

                if url not in all_entries:
                    all_entries[url] = entry
                    continue

                existing = all_entries[url]

                if strategy == "prefer_live":
                    # Se l'esistente ha archive_url (CDX) e il nuovo no (live), sostituisci
                    if existing.get("archive_url") and not entry.get("archive_url"):
                        all_entries[url] = entry
                    elif not existing.get("archive_url") and entry.get("archive_url"):
                        # Mantieni il live, ma aggiungi info CDX
                        existing["archive_url"] = entry.get("archive_url")
                        existing["cdx_metadata"] = entry.get("cdx_metadata")
                elif strategy == "prefer_cdx":
                    if not existing.get("archive_url") and entry.get("archive_url"):
                        all_entries[url] = entry
                elif strategy == "union":
                    # Tieni quello con più metadati
                    if _metadata_score(entry) > _metadata_score(existing):
                        all_entries[url] = entry

        # Ri-indicizza nella collezione target
        merged_entries = []
        for url, entry in all_entries.items():
            entry["id"] = _stable_id(target_collection_id, url)
            entry["collection_id"] = target_collection_id
            entry["discovered_at"] = datetime.now(timezone.utc).isoformat()
            merged_entries.append(entry)

        await self.es.bulk_index_entries(merged_entries)

        # Aggiorna stats target
        stats = await self.es.get_collection_stats(target_collection_id)
        await self.es.update_collection(target_collection_id, {
            "status": "ready",
            "stats": stats,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        })

        return {
            "merged_count": len(merged_entries),
            "source_counts": source_counts,
            "strategy": strategy,
        }


def _metadata_score(entry: dict) -> int:
    """Calcola uno score basato sulla completezza dei metadati."""
    score = 0
    if entry.get("cdx_metadata"):
        score += 1
    if entry.get("http_metadata"):
        score += 2
    if entry.get("file_metadata"):
        score += 3
    if entry.get("structure_metadata"):
        score += 2
    return score
