"""IPA Service - FastAPI standalone microservice for Italian PA registry."""

from __future__ import annotations

import asyncio
import os

from fastapi import FastAPI, HTTPException, Query

from .ipa_store import IPAStore
from .sync import check_and_sync, discover_transparency_url

store = IPAStore()
store.load_from_cache()

app = FastAPI(title="IPA Service", version="1.0.0")


@app.on_event("startup")
async def _startup() -> None:
    sync_on_start = os.environ.get("IPA_SYNC_ON_START", "false").strip().lower() in ("1", "true", "yes", "on")
    if sync_on_start:
        asyncio.create_task(check_and_sync(store))


@app.get("/health")
async def health():
    return {"status": "ok", "administrations": store.count}


@app.get("/administrations")
async def search_administrations(
    q: str = Query("", description="Search query"),
    limit: int = Query(10, ge=1, le=500),
):
    results = store.search(query=q, limit=limit)
    return {"data": results, "total": len(results)}


@app.get("/pas")
async def list_pas(limit: int = Query(200, ge=1, le=5000)):
    return store.list_codes(limit=limit)


@app.get("/administrations/{code}")
async def get_administration(code: str):
    admin = store.find_by_code(code)
    if not admin:
        raise HTTPException(status_code=404, detail="Administration not found")
    if not admin.transparency_url:
        await discover_transparency_url(store, code)
    return {"data": admin}


@app.get("/pa/{code}/transparency-url")
async def get_transparency_url(code: str):
    url = await discover_transparency_url(store, code)
    return {"url": url}


@app.post("/sync")
async def start_sync():
    asyncio.create_task(check_and_sync(store))
    return {"status": "sync_started"}


@app.get("/sync/status")
async def sync_status():
    return {
        "status": "synced",
        "data_source": "ipa_opendata",
        "count": store.count,
        "message": f"{store.count} administrations loaded",
    }
