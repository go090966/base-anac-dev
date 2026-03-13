import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.routes.ner import router as ner_router
from app.services.ner_engine import NEREngine

# Singleton engine caricato una volta sola all'avvio
_ner_engine: NEREngine | None = None


def get_ner_engine() -> NEREngine:
    if _ner_engine is None:
        raise RuntimeError("NER engine non ancora inizializzato")
    return _ner_engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _ner_engine
    logger.info("Caricamento modello SpaCy it_core_news_lg...")
    _ner_engine = NEREngine()
    logger.info("Modello SpaCy caricato correttamente.")
    yield
    _ner_engine = None


app = FastAPI(
    title="NER Service MS",
    description="Microservizio NER (Named Entity Recognition) per testi italiani — SpaCy it_core_news_lg",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ner_router, prefix="/api/ner")


@app.get("/health")
async def root_health():
    return {"status": "ok", "service": "ner-service-ms"}
