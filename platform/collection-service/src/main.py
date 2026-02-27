"""Collection Service — API CRUD collezioni e URL entries."""
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware

from .es_client import ESClient
from .job_manager import JobManager
from .orchestrator import Orchestrator
from .merge_engine import MergeEngine
from .models import (
    CollectionCreate, CollectionUpdate, BulkTagRequest, BulkDeleteRequest,
)

logger = logging.getLogger(__name__)

es_client = ESClient()
job_manager = JobManager()
orchestrator: Optional[Orchestrator] = None
merge_engine: Optional[MergeEngine] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global orchestrator, merge_engine
    await es_client.init()
    await job_manager.init()
    orchestrator = Orchestrator(es_client, job_manager)
    merge_engine = MergeEngine(es_client)
    yield
    await orchestrator.close()
    await job_manager.close()
    await es_client.close()


app = FastAPI(
    title="Collection Service",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/api/collections",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Health ──────────────────────────────────────────────────────────
@app.get("/api/collections/health")
async def health():
    return {"status": "ok", "service": "collection-service"}


# ── CRUD Collezioni ─────────────────────────────────────────────────
@app.post("/api/collections", status_code=201)
async def create_collection(body: CollectionCreate):
    """Crea una nuova collezione."""
    now = datetime.now(timezone.utc).isoformat()
    doc = {
        "name": body.name,
        "description": body.description or "",
        "root_url": body.root_url,
        "source": body.source,
        "pa_code": body.pa_code,
        "config": body.config.model_dump() if body.config else {},
        "status": "created",
        "stats": {"total_urls": 0, "total_files": 0, "total_size_bytes": 0},
        "tags": body.tags or [],
        "created_at": now,
        "updated_at": now,
    }
    collection_id = await es_client.create_collection(doc)
    return {"id": collection_id, **doc}


@app.get("/api/collections")
async def list_collections(
    q: Optional[str] = None,
    source: Optional[str] = None,
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
):
    """Lista collezioni con filtri e paginazione."""
    filters = {}
    if source:
        filters["source"] = source
    if status:
        filters["status"] = status

    result = await es_client.search_collections(
        query=q,
        filters=filters,
        from_=(page - 1) * size,
        size=size,
    )
    return {
        "collections": result["collections"],
        "total": result["total"],
        "page": page,
        "size": size,
    }


@app.get("/api/collections/{collection_id}")
async def get_collection(collection_id: str):
    """Dettaglio collezione con stats."""
    col = await es_client.get_collection(collection_id)
    if not col:
        raise HTTPException(404, "Collezione non trovata")
    return col


@app.put("/api/collections/{collection_id}")
async def update_collection(collection_id: str, body: CollectionUpdate):
    """Aggiorna una collezione."""
    update_data = body.model_dump(exclude_unset=True)
    update_data["updated_at"] = datetime.now(timezone.utc).isoformat()
    if body.config:
        update_data["config"] = body.config.model_dump()
    await es_client.update_collection(collection_id, update_data)
    return await es_client.get_collection(collection_id)


@app.delete("/api/collections/{collection_id}", status_code=204)
async def delete_collection(collection_id: str):
    """Elimina una collezione e tutte le sue URL entries."""
    await es_client.delete_all_entries(collection_id)
    await es_client.delete_collection(collection_id)


# ── URL Entries ─────────────────────────────────────────────────────
@app.get("/api/collections/{collection_id}/entries")
async def list_entries(
    collection_id: str,
    q: Optional[str] = None,
    kind: Optional[str] = None,
    extension: Optional[str] = None,
    at_section_l1: Optional[str] = None,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    sort: str = Query("discovered_at:desc"),
):
    """Lista URL entries con filtri, paginazione, e sort."""
    filters = {}
    if kind:
        filters["kind"] = kind
    if extension:
        filters["extension"] = extension
    if at_section_l1:
        filters["structure_metadata.at_section_l1"] = at_section_l1

    result = await es_client.search_entries(
        collection_id=collection_id,
        query=q,
        filters=filters,
        from_=(page - 1) * size,
        size=size,
        sort=sort,
    )
    return {
        "entries": result["entries"],
        "total": result["total"],
        "page": page,
        "size": size,
    }


@app.get("/api/collections/{collection_id}/entries/{entry_id}")
async def get_entry(collection_id: str, entry_id: str):
    """Dettaglio URL entry."""
    entry = await es_client.get_entry(entry_id)
    if not entry or entry.get("collection_id") != collection_id:
        raise HTTPException(404, "Entry non trovata")
    return entry


@app.delete("/api/collections/{collection_id}/entries/{entry_id}", status_code=204)
async def delete_entry(collection_id: str, entry_id: str):
    """Elimina una URL entry."""
    await es_client.delete_entry(entry_id)


# ── Azioni Batch ────────────────────────────────────────────────────
@app.post("/api/collections/{collection_id}/entries/bulk-tag")
async def bulk_tag(collection_id: str, body: BulkTagRequest):
    """Aggiunge tag a entries selezionate."""
    updates = []
    for entry_id in body.entry_ids:
        updates.append((entry_id, {"user_metadata.tags": body.tags}))
    await es_client.bulk_update_entries(updates)
    return {"updated": len(body.entry_ids)}


@app.post("/api/collections/{collection_id}/entries/bulk-delete")
async def bulk_delete(collection_id: str, body: BulkDeleteRequest):
    """Elimina entries selezionate."""
    for entry_id in body.entry_ids:
        await es_client.delete_entry(entry_id)
    return {"deleted": len(body.entry_ids)}


# ── Operazioni Orchestrate ──────────────────────────────────────────
@app.post("/api/collections/{collection_id}/discover")
async def discover(collection_id: str, background_tasks: BackgroundTasks):
    """Avvia discovery CDX/live per la collezione (async)."""
    col = await es_client.get_collection(collection_id)
    if not col:
        raise HTTPException(404, "Collezione non trovata")

    async def _run():
        await orchestrator.discover(collection_id, col)

    background_tasks.add_task(_run)
    return {"message": "Discovery avviata", "collection_id": collection_id}


@app.post("/api/collections/{collection_id}/enrich")
async def enrich(
    collection_id: str,
    background_tasks: BackgroundTasks,
    level: str = Query("http", enum=["http", "full"]),
):
    """Avvia enrichment metadati (async)."""
    col = await es_client.get_collection(collection_id)
    if not col:
        raise HTTPException(404, "Collezione non trovata")

    async def _run():
        await orchestrator.enrich(collection_id, level)

    background_tasks.add_task(_run)
    return {"message": f"Enrichment {level} avviato", "collection_id": collection_id}


@app.post("/api/collections/{collection_id}/classify")
async def classify(collection_id: str, background_tasks: BackgroundTasks):
    """Avvia classificazione d.lgs. 33/2013 (async)."""
    col = await es_client.get_collection(collection_id)
    if not col:
        raise HTTPException(404, "Collezione non trovata")

    async def _run():
        await orchestrator.classify(collection_id)

    background_tasks.add_task(_run)
    return {"message": "Classificazione avviata", "collection_id": collection_id}


# ── Merge ───────────────────────────────────────────────────────────
@app.post("/api/collections/{collection_id}/merge")
async def merge(
    collection_id: str,
    source_ids: list[str],
    strategy: str = Query("prefer_live", enum=["prefer_live", "prefer_cdx", "union"]),
):
    """Merge entries da altre collezioni nella target."""
    result = await merge_engine.merge(collection_id, source_ids, strategy)
    return result


# ── Tree ────────────────────────────────────────────────────────────
@app.get("/api/collections/{collection_id}/tree")
async def get_tree(collection_id: str):
    """Costruisce e restituisce albero AT."""
    col = await es_client.get_collection(collection_id)
    if not col:
        raise HTTPException(404, "Collezione non trovata")
    return await orchestrator.build_tree(collection_id)


# ── Stats & Aggregazioni ───────────────────────────────────────────
@app.get("/api/collections/{collection_id}/stats")
async def get_stats(collection_id: str):
    """Statistiche aggregati della collezione."""
    stats = await es_client.get_collection_stats(collection_id)
    return stats


# ── Jobs ────────────────────────────────────────────────────────────
@app.get("/api/collections/jobs")
async def list_all_jobs(limit: int = Query(20, ge=1, le=100)):
    """Lista tutti i job recenti."""
    return await job_manager.list_jobs(limit=limit)


@app.get("/api/collections/{collection_id}/jobs")
async def list_collection_jobs(collection_id: str, limit: int = Query(20, ge=1, le=100)):
    """Lista job di una collezione."""
    return await job_manager.list_jobs(collection_id=collection_id, limit=limit)


@app.get("/api/collections/jobs/{job_id}")
async def get_job(job_id: str):
    """Dettaglio job."""
    job = await job_manager.get_job(job_id)
    if not job:
        raise HTTPException(404, "Job non trovato")
    return job


# ── Export ──────────────────────────────────────────────────────────
@app.get("/api/collections/{collection_id}/export")
async def export_collection(
    collection_id: str,
    format: str = Query("json", enum=["json", "csv"]),
):
    """Esporta tutti gli entries della collezione."""
    result = await es_client.search_entries(collection_id, size=10000)
    entries = result["entries"]

    if format == "csv":
        import csv
        import io
        from fastapi.responses import StreamingResponse

        output = io.StringIO()
        if entries:
            writer = csv.DictWriter(output, fieldnames=["original_url", "archive_url", "filename", "extension", "kind"])
            writer.writeheader()
            for e in entries:
                writer.writerow({
                    "original_url": e.get("original_url", ""),
                    "archive_url": e.get("archive_url", ""),
                    "filename": e.get("filename", ""),
                    "extension": e.get("extension", ""),
                    "kind": e.get("kind", ""),
                })
        return StreamingResponse(
            io.BytesIO(output.getvalue().encode("utf-8")),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={collection_id}.csv"},
        )

    return {"collection_id": collection_id, "total": len(entries), "entries": entries}
