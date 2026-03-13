"""
news-crawler-ms — Microservizio di crawling notizie basato su Crawl4AI.

Usa il servizio crawl4ai (headless Chromium) per estrarre articoli da
pagine di ricerca di testate giornalistiche italiane, filtrando per PA.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from .routes import news


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("news-crawler-ms avviato")
    yield
    logger.info("news-crawler-ms fermato")


app = FastAPI(
    title="News Crawler MS",
    description="Crawling notizie PA da testate italiane via Crawl4AI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(news.router, prefix="/api/news-crawler")


@app.get("/api/news-crawler/health")
async def health():
    return {"status": "ok", "service": "news-crawler-ms"}
