"""Routes news-crawler-ms."""
from __future__ import annotations

import asyncio
from typing import List, Optional

from fastapi import APIRouter, Query
from loguru import logger
from pydantic import BaseModel

from ..services.cache import get_cached, set_cached
from ..services.crawl4ai_client import make_crawl4ai_client
from ..services.news_crawler import NEWS_SOURCES, crawl_news_source

router = APIRouter()


class ArticleOut(BaseModel):
    title: str
    url: str
    snippet: str
    date: str
    source_name: str


class ScanResponse(BaseModel):
    articles: List[ArticleOut]
    total: int
    sources_scanned: int
    pa_name: str
    from_cache: bool


@router.get("/scan", response_model=ScanResponse)
async def scan_news(
    pa_name: str = Query(..., description="Nome dell'amministrazione pubblica"),
    max_per_source: int = Query(default=8, ge=1, le=20),
    force_refresh: bool = Query(default=False),
    sources: Optional[str] = Query(default=None, description="Nomi fonti separati da virgola (default: tutte)"),
):
    """
    Crawla le testate configurate cercando notizie relative alla PA specificata.
    Usa la cache Redis (TTL 30 min) per evitare crawl ripetuti.
    """
    # Seleziona le fonti richieste
    active_sources = NEWS_SOURCES
    if sources:
        requested = {s.strip().lower() for s in sources.split(",")}
        active_sources = [s for s in NEWS_SOURCES if s["name"].lower() in requested]
        if not active_sources:
            active_sources = NEWS_SOURCES

    client = make_crawl4ai_client()
    all_articles: List[dict] = []
    from_cache_count = 0

    async def _crawl_source(src: dict) -> List[dict]:
        nonlocal from_cache_count
        if not force_refresh:
            cached = get_cached(pa_name, src["name"])
            if cached is not None:
                from_cache_count += 1
                return cached
        arts = await crawl_news_source(client, src, pa_name, max_per_source)
        set_cached(pa_name, src["name"], arts)
        return arts

    # Crawla tutte le fonti in parallelo (massimo 4 concurrent per non sovraccaricare crawl4ai)
    sem = asyncio.Semaphore(4)

    async def _bounded_crawl(src: dict) -> List[dict]:
        async with sem:
            return await _crawl_source(src)

    results = await asyncio.gather(*[_bounded_crawl(src) for src in active_sources])
    for arts in results:
        all_articles.extend(arts)

    # Deduplica per URL
    seen: set = set()
    unique = []
    for a in all_articles:
        if a["url"] not in seen:
            seen.add(a["url"])
            unique.append(a)

    return ScanResponse(
        articles=[ArticleOut(**a) for a in unique],
        total=len(unique),
        sources_scanned=len(active_sources),
        pa_name=pa_name,
        from_cache=(from_cache_count == len(active_sources)),
    )


@router.get("/sources")
async def list_sources():
    """Elenca le testate configurate."""
    return {
        "sources": [
            {"name": s["name"], "search_url_template": s["search_url"]}
            for s in NEWS_SOURCES
        ]
    }


@router.get("/crawl4ai-health")
async def crawl4ai_health():
    """Verifica che il servizio crawl4ai sia raggiungibile."""
    client = make_crawl4ai_client()
    ok = await client.health()
    return {"crawl4ai_reachable": ok}
