"""CDX Service — Query Wayback Machine CDX API."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .cdx_client import CdxClient
from .rate_limiter import RateLimiter
from .models import DiscoverRequest, DiscoverResponse, AvailabilityResponse

cdx_client: CdxClient


@asynccontextmanager
async def lifespan(app: FastAPI):
    global cdx_client
    cdx_client = CdxClient()
    yield
    await cdx_client.close()


app = FastAPI(
    title="CDX Service",
    description="Query Wayback Machine CDX API per discovery URL archiviati",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "service": "cdx-service",
        "rate_limiter": cdx_client.rate_limiter.stats(),
    }


@app.post("/api/discover", response_model=DiscoverResponse)
async def discover(request: DiscoverRequest):
    """Scopri URL archiviati per un dominio/path tramite CDX API."""
    results = await cdx_client.discover(
        url=request.url,
        file_types=request.file_types,
        scan_mode=request.scan_mode,
        limit=request.limit,
        start_date=request.start_date,
        end_date=request.end_date,
    )
    return results


@app.get("/api/availability", response_model=AvailabilityResponse)
async def check_availability(url: str):
    """Verifica disponibilità di un URL su Wayback Machine."""
    result = await cdx_client.check_availability(url)
    return result


@app.get("/api/snapshots")
async def list_snapshots(url: str, limit: int = 20):
    """Lista snapshot temporali per un URL."""
    snapshots = await cdx_client.get_snapshots(url, limit)
    return {"url": url, "snapshots": snapshots, "count": len(snapshots)}
