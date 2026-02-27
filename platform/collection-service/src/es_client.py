"""Elasticsearch client wrapper for Collection Service."""
import os
import logging
from typing import Optional
from elasticsearch import AsyncElasticsearch

logger = logging.getLogger(__name__)

ES_URL = os.getenv("ELASTICSEARCH_URL", "http://localhost:9200")
COLLECTIONS_INDEX = "url-collections"
ENTRIES_INDEX = "url-entries"


class ESClient:
    """Client Elasticsearch per collezioni e URL entries."""

    def __init__(self):
        self.es = AsyncElasticsearch([ES_URL])

    async def init(self):
        """Verify connectivity."""
        await self.es.info()
        logger.info("Connected to Elasticsearch at %s", ES_URL)

    async def close(self):
        await self.es.close()

    # ── Collections ──

    async def index_collection(self, collection_id: str, body: dict):
        await self.es.index(index=COLLECTIONS_INDEX, id=collection_id, document=body)
        await self.es.indices.refresh(index=COLLECTIONS_INDEX)

    async def get_collection(self, collection_id: str) -> Optional[dict]:
        try:
            result = await self.es.get(index=COLLECTIONS_INDEX, id=collection_id)
            return result["_source"]
        except Exception:
            return None

    async def search_collections(self, query: dict, size: int = 50) -> list[dict]:
        result = await self.es.search(index=COLLECTIONS_INDEX, body=query, size=size)
        return [
            {**hit["_source"], "id": hit["_id"]}
            for hit in result["hits"]["hits"]
        ]

    async def delete_collection(self, collection_id: str):
        await self.es.delete(index=COLLECTIONS_INDEX, id=collection_id, ignore=[404])
        # Elimina tutte le URL entries associate
        await self.es.delete_by_query(
            index=ENTRIES_INDEX,
            body={"query": {"term": {"collection_id": collection_id}}},
            ignore=[404],
        )

    async def update_collection(self, collection_id: str, doc: dict):
        await self.es.update(index=COLLECTIONS_INDEX, id=collection_id, doc=doc)

    # ── URL Entries ──

    async def bulk_index_entries(self, entries: list[dict]):
        """Bulk index URL entries."""
        if not entries:
            return
        actions = []
        for entry in entries:
            actions.append({"index": {"_index": ENTRIES_INDEX, "_id": entry["id"]}})
            actions.append(entry)
        await self.es.bulk(operations=actions, refresh="wait_for")

    async def get_entry(self, entry_id: str) -> Optional[dict]:
        try:
            result = await self.es.get(index=ENTRIES_INDEX, id=entry_id)
            return {**result["_source"], "id": result["_id"]}
        except Exception:
            return None

    async def search_entries(self, collection_id: str, query: dict = None, size: int = 100, from_: int = 0) -> dict:
        body = {
            "query": {
                "bool": {
                    "must": [{"term": {"collection_id": collection_id}}]
                }
            },
            "size": size,
            "from": from_,
            "sort": [{"discovered_at": "desc"}],
        }

        if query:
            if "search" in query:
                body["query"]["bool"]["must"].append({
                    "multi_match": {
                        "query": query["search"],
                        "fields": ["filename", "original_url", "file_metadata.title"],
                    }
                })
            if "mimetype" in query:
                body["query"]["bool"]["filter"] = body["query"]["bool"].get("filter", [])
                body["query"]["bool"]["filter"].append({"term": {"cdx_metadata.mimetype": query["mimetype"]}})
            if "section_l1" in query:
                body["query"]["bool"]["filter"] = body["query"]["bool"].get("filter", [])
                body["query"]["bool"]["filter"].append({"term": {"structure_metadata.at_section_l1": query["section_l1"]}})

        result = await self.es.search(index=ENTRIES_INDEX, body=body)
        hits = [
            {**hit["_source"], "id": hit["_id"]}
            for hit in result["hits"]["hits"]
        ]
        return {"entries": hits, "total": result["hits"]["total"]["value"]}

    async def update_entry(self, entry_id: str, doc: dict):
        await self.es.update(index=ENTRIES_INDEX, id=entry_id, doc=doc)

    async def delete_entry(self, entry_id: str):
        await self.es.delete(index=ENTRIES_INDEX, id=entry_id, ignore=[404])

    async def bulk_update_entries(self, updates: list[tuple[str, dict]]):
        """Bulk update URL entries. updates = [(entry_id, partial_doc), ...]"""
        if not updates:
            return
        actions = []
        for entry_id, doc in updates:
            actions.append({"update": {"_index": ENTRIES_INDEX, "_id": entry_id}})
            actions.append({"doc": doc})
        await self.es.bulk(operations=actions, refresh="wait_for")

    async def bulk_delete_entries(self, entry_ids: list[str]):
        if not entry_ids:
            return
        actions = []
        for eid in entry_ids:
            actions.append({"delete": {"_index": ENTRIES_INDEX, "_id": eid}})
        await self.es.bulk(operations=actions, refresh="wait_for")

    async def get_collection_stats(self, collection_id: str) -> dict:
        """Calcola statistiche aggregate per una collezione."""
        body = {
            "query": {"term": {"collection_id": collection_id}},
            "size": 0,
            "aggs": {
                "total_size": {"sum": {"field": "cdx_metadata.length"}},
                "by_mimetype": {"terms": {"field": "extension", "size": 20}},
                "by_section": {"terms": {"field": "structure_metadata.at_section_l1", "size": 30}},
                "by_enrichment_cdx": {"terms": {"field": "enrichment_status.cdx", "size": 5}},
            }
        }
        result = await self.es.search(index=ENTRIES_INDEX, body=body)
        aggs = result.get("aggregations", {})

        return {
            "total_urls": result["hits"]["total"]["value"],
            "total_size_bytes": int(aggs.get("total_size", {}).get("value", 0)),
            "by_mimetype": {b["key"]: b["doc_count"] for b in aggs.get("by_mimetype", {}).get("buckets", [])},
            "by_section_l1": {b["key"]: b["doc_count"] for b in aggs.get("by_section", {}).get("buckets", [])},
            "by_enrichment": {b["key"]: b["doc_count"] for b in aggs.get("by_enrichment_cdx", {}).get("buckets", [])},
        }
