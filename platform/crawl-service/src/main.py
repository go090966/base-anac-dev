"""Crawl Service — crawler live BFS per siti di Amministrazione Trasparente."""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import CrawlRequest, CrawlEntry, CrawlResponse
from .crawler import BFSCrawler

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Crawl service ready")
    yield


app = FastAPI(
    title="Crawl Service",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/api/crawl",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/crawl/health")
async def health():
    return {"status": "ok", "service": "crawl-service"}


@app.post("/api/crawl", response_model=CrawlResponse)
async def crawl(body: CrawlRequest):
    """Esegue crawl BFS su un sito live."""
    crawler = BFSCrawler(
        file_types=body.file_types,
        max_depth=body.max_depth,
        limit=body.limit,
    )

    try:
        entries = await crawler.crawl(body.url)
        return CrawlResponse(
            entries=[CrawlEntry(**e) for e in entries],
            total=len(entries),
            root_url=body.url,
            pages_visited=len(crawler.visited),
        )
    finally:
        await crawler.close()
