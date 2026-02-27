"""Metadata Service — Estrazione metadati HTTP e file-internal multi-formato."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .http_extractor import HttpExtractor
from .file_extractor import FileExtractor
from .models import (
    HttpEnrichRequest, HttpEnrichResponse,
    FileEnrichRequest, FileEnrichResponse,
    SingleExtractRequest, SingleExtractResponse,
)

http_extractor: HttpExtractor
file_extractor: FileExtractor


@asynccontextmanager
async def lifespan(app: FastAPI):
    global http_extractor, file_extractor
    http_extractor = HttpExtractor()
    file_extractor = FileExtractor()
    yield
    await http_extractor.close()


app = FastAPI(
    title="Metadata Service",
    description="Estrazione metadati HTTP e file-internal multi-formato",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/api/health")
async def health():
    return {"status": "healthy", "service": "metadata-service"}


@app.post("/api/enrich/http", response_model=HttpEnrichResponse)
async def enrich_http(request: HttpEnrichRequest):
    """Arricchisci URL entries con metadati HTTP (HEAD request)."""
    results = []
    for entry in request.entries:
        url = entry.archive_url or entry.url
        metadata = await http_extractor.extract(url)
        results.append({"url": entry.url, "http_metadata": metadata})
    return HttpEnrichResponse(results=results)


@app.post("/api/enrich/file", response_model=FileEnrichResponse)
async def enrich_file(request: FileEnrichRequest):
    """Arricchisci URL entries con metadati file-internal."""
    results = []
    for entry in request.entries:
        url = entry.archive_url or entry.url
        metadata = await file_extractor.extract(url, entry.mimetype)
        results.append({"url": entry.url, "file_metadata": metadata})
    return FileEnrichResponse(results=results)


@app.post("/api/extract-single", response_model=SingleExtractResponse)
async def extract_single(request: SingleExtractRequest):
    """Estrai metadati completi per un singolo URL."""
    url = request.archive_url or request.url
    http_meta = await http_extractor.extract(url)
    file_meta = await file_extractor.extract(url, request.mimetype)
    return SingleExtractResponse(
        url=request.url,
        http_metadata=http_meta,
        file_metadata=file_meta,
    )


@app.get("/api/supported-types")
async def supported_types():
    """Lista MIME types supportati per estrazione file."""
    return {
        "supported": file_extractor.supported_types(),
    }
