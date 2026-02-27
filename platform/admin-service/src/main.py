"""Admin Service — configurazione, Tabella1, templates, audit, health."""
import logging
import os
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from typing import Optional

import asyncpg
import httpx
from elasticsearch import AsyncElasticsearch
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .models import (
    AdminConfig, Tabella1Section, Tabella1Update,
    TemplateConfig, AuditEntry, ServiceHealth,
)

logger = logging.getLogger(__name__)

ES_URL = os.getenv("ELASTICSEARCH_URL", "http://elasticsearch:9200")
PG_DSN = os.getenv("POSTGRES_URL", "postgresql://platform:platform_secret@postgres:5432/platform")

SERVICES = {
    "ipa-service": "http://ipa-service:8001/api/ipa/health",
    "cdx-service": "http://cdx-service:8003/api/cdx/health",
    "metadata-service": "http://metadata-service:8004/api/metadata/health",
    "collection-service": "http://collection-service:8005/api/collections/health",
    "tree-service": "http://tree-service:8009/api/tree/health",
    "search-service": "http://search-service:8010/api/search/health",
}

es: Optional[AsyncElasticsearch] = None
pg_pool: Optional[asyncpg.Pool] = None
http_client: Optional[httpx.AsyncClient] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global es, pg_pool, http_client
    es = AsyncElasticsearch(ES_URL)
    pg_pool = await asyncpg.create_pool(PG_DSN, min_size=2, max_size=5)
    http_client = httpx.AsyncClient(timeout=10)
    # Seed tabella1 se non esiste
    await _seed_tabella1()
    yield
    await es.close()
    await pg_pool.close()
    await http_client.aclose()


app = FastAPI(
    title="Admin Service",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/api/admin",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Health ──────────────────────────────────────────────────────────
@app.get("/api/admin/health")
async def health():
    return {"status": "ok", "service": "admin-service"}


# ── Health Aggregato ────────────────────────────────────────────────
@app.get("/api/admin/health/services")
async def services_health():
    """Verifica stato di tutti i microservizi."""
    results = []
    for name, url in SERVICES.items():
        svc = ServiceHealth(name=name, url=url)
        try:
            start = time.monotonic()
            resp = await http_client.get(url)
            svc.response_time_ms = round((time.monotonic() - start) * 1000, 1)
            svc.status = "ok" if resp.status_code == 200 else "degraded"
        except Exception as e:
            svc.status = "down"
            svc.error = str(e)
        results.append(svc.model_dump())

    # Check elasticsearch
    try:
        start = time.monotonic()
        info = await es.info()
        elapsed = round((time.monotonic() - start) * 1000, 1)
        results.append({"name": "elasticsearch", "url": ES_URL, "status": "ok", "response_time_ms": elapsed})
    except Exception as e:
        results.append({"name": "elasticsearch", "url": ES_URL, "status": "down", "error": str(e)})

    return {"services": results}


# ── Tabella 1 d.lgs. 33/2013 ──────────────────────────────────────
@app.get("/api/admin/tabella1")
async def get_tabella1():
    """Restituisce la Tabella 1 completa."""
    result = await es.get(index="admin-config", id="tabella1", ignore=[404])
    if result.get("found"):
        return result["_source"]
    return {"sections": []}


@app.put("/api/admin/tabella1")
async def update_tabella1(body: Tabella1Update):
    """Aggiorna la Tabella 1."""
    doc = {
        "key": "tabella1",
        "sections": [s.model_dump() for s in body.sections],
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
    await es.index(index="admin-config", id="tabella1", document=doc)
    await _log_audit("update", "tabella1", details={"sections_count": len(body.sections)})
    return doc


# ── Configurazione Globale ──────────────────────────────────────────
@app.get("/api/admin/config")
async def list_config():
    """Lista tutte le configurazioni."""
    result = await es.search(
        index="admin-config",
        body={"query": {"bool": {"must_not": [{"term": {"key": "tabella1"}}]}}},
        size=100,
    )
    return {
        "configs": [
            {**hit["_source"], "id": hit["_id"]}
            for hit in result["hits"]["hits"]
        ]
    }


@app.get("/api/admin/config/{key}")
async def get_config(key: str):
    """Ottieni configurazione per chiave."""
    result = await es.search(
        index="admin-config",
        body={"query": {"term": {"key": key}}},
        size=1,
    )
    hits = result["hits"]["hits"]
    if not hits:
        raise HTTPException(404, f"Config '{key}' non trovata")
    return {**hits[0]["_source"], "id": hits[0]["_id"]}


@app.put("/api/admin/config/{key}")
async def set_config(key: str, body: AdminConfig):
    """Imposta configurazione."""
    doc = body.model_dump()
    doc["updated_at"] = datetime.now(timezone.utc).isoformat()
    await es.index(index="admin-config", id=f"config_{key}", document=doc)
    await _log_audit("update", "config", resource_id=key)
    return doc


# ── Templates ───────────────────────────────────────────────────────
@app.get("/api/admin/templates")
async def list_templates():
    """Lista template configurazione collezioni."""
    result = await es.search(
        index="admin-config",
        body={"query": {"term": {"key": "template"}}},
        size=50,
    )
    return {
        "templates": [
            {**hit["_source"], "id": hit["_id"]}
            for hit in result["hits"]["hits"]
        ]
    }


@app.post("/api/admin/templates", status_code=201)
async def create_template(body: TemplateConfig):
    """Crea un template."""
    doc = {
        "key": "template",
        **body.model_dump(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    result = await es.index(index="admin-config", document=doc)
    await _log_audit("create", "template", resource_id=result["_id"])
    return {**doc, "id": result["_id"]}


@app.delete("/api/admin/templates/{template_id}", status_code=204)
async def delete_template(template_id: str):
    """Elimina un template."""
    await es.delete(index="admin-config", id=template_id, ignore=[404])
    await _log_audit("delete", "template", resource_id=template_id)


# ── Audit Log ───────────────────────────────────────────────────────
@app.get("/api/admin/audit")
async def list_audit(
    action: Optional[str] = None,
    resource: Optional[str] = None,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
):
    """Lista audit log."""
    conditions = ["1=1"]
    params = []
    idx = 1

    if action:
        conditions.append(f"action = ${idx}")
        params.append(action)
        idx += 1
    if resource:
        conditions.append(f"resource = ${idx}")
        params.append(resource)
        idx += 1

    where = " AND ".join(conditions)
    offset = (page - 1) * size

    async with pg_pool.acquire() as conn:
        rows = await conn.fetch(
            f"SELECT * FROM audit_log WHERE {where} ORDER BY timestamp DESC LIMIT ${idx} OFFSET ${idx+1}",
            *params, size, offset,
        )
        total = await conn.fetchval(
            f"SELECT COUNT(*) FROM audit_log WHERE {where}", *params,
        )
    return {
        "entries": [dict(r) for r in rows],
        "total": total,
        "page": page,
        "size": size,
    }


@app.post("/api/admin/audit", status_code=201)
async def create_audit_entry(body: AuditEntry):
    """Crea entry audit log."""
    await _log_audit(
        body.action, body.resource,
        resource_id=body.resource_id,
        details=body.details,
        user=body.user,
    )
    return {"status": "logged"}


# ── Helpers ─────────────────────────────────────────────────────────
async def _log_audit(
    action: str, resource: str,
    resource_id: str = None,
    details: dict = None,
    user: str = None,
):
    """Scrive nel audit_log PostgreSQL."""
    try:
        import json
        async with pg_pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO audit_log (action, resource, resource_id, details, "user", timestamp)
                VALUES ($1, $2, $3, $4::jsonb, $5, $6)
                """,
                action, resource, resource_id,
                json.dumps(details) if details else None,
                user,
                datetime.now(timezone.utc),
            )
    except Exception as e:
        logger.error(f"Audit log failed: {e}")


async def _seed_tabella1():
    """Inserisce la Tabella 1 di default se non esiste."""
    try:
        exists = await es.exists(index="admin-config", id="tabella1")
        if exists:
            return

        sections = [
            {"code": "1", "label_l1": "Disposizioni generali", "label_l2": None},
            {"code": "1.1", "label_l1": "Disposizioni generali", "label_l2": "Piano triennale per la prevenzione della corruzione e della trasparenza"},
            {"code": "1.2", "label_l1": "Disposizioni generali", "label_l2": "Atti generali"},
            {"code": "1.3", "label_l1": "Disposizioni generali", "label_l2": "Oneri informativi per cittadini e imprese"},
            {"code": "1.4", "label_l1": "Disposizioni generali", "label_l2": "Burocrazia zero"},
            {"code": "2", "label_l1": "Organizzazione", "label_l2": None},
            {"code": "2.1", "label_l1": "Organizzazione", "label_l2": "Titolari di incarichi politici, di amministrazione, di direzione o di governo"},
            {"code": "2.2", "label_l1": "Organizzazione", "label_l2": "Sanzioni per mancata comunicazione dei dati"},
            {"code": "2.3", "label_l1": "Organizzazione", "label_l2": "Rendiconti gruppi consiliari regionali/provinciali"},
            {"code": "2.4", "label_l1": "Organizzazione", "label_l2": "Articolazione degli uffici"},
            {"code": "2.5", "label_l1": "Organizzazione", "label_l2": "Telefono e posta elettronica"},
            {"code": "3", "label_l1": "Consulenti e collaboratori", "label_l2": None},
            {"code": "3.1", "label_l1": "Consulenti e collaboratori", "label_l2": "Titolari di incarichi di collaborazione o consulenza"},
            {"code": "4", "label_l1": "Personale", "label_l2": None},
            {"code": "4.1", "label_l1": "Personale", "label_l2": "Titolari di incarichi dirigenziali amministrativi di vertice"},
            {"code": "4.2", "label_l1": "Personale", "label_l2": "Titolari di incarichi dirigenziali"},
            {"code": "4.3", "label_l1": "Personale", "label_l2": "Dirigenti cessati"},
            {"code": "4.4", "label_l1": "Personale", "label_l2": "Dotazione organica"},
            {"code": "4.5", "label_l1": "Personale", "label_l2": "Personale non a tempo indeterminato"},
            {"code": "4.6", "label_l1": "Personale", "label_l2": "Tassi di assenza"},
            {"code": "4.7", "label_l1": "Personale", "label_l2": "Incarichi conferiti e autorizzati ai dipendenti"},
            {"code": "4.8", "label_l1": "Personale", "label_l2": "Contrattazione collettiva"},
            {"code": "4.9", "label_l1": "Personale", "label_l2": "Contrattazione integrativa"},
            {"code": "4.10", "label_l1": "Personale", "label_l2": "OIV"},
            {"code": "5", "label_l1": "Bandi di concorso", "label_l2": None},
            {"code": "6", "label_l1": "Performance", "label_l2": None},
            {"code": "6.1", "label_l1": "Performance", "label_l2": "Sistema di misurazione e valutazione della Performance"},
            {"code": "6.2", "label_l1": "Performance", "label_l2": "Piano della Performance"},
            {"code": "6.3", "label_l1": "Performance", "label_l2": "Relazione sulla Performance"},
            {"code": "6.4", "label_l1": "Performance", "label_l2": "Ammontare complessivo dei premi"},
            {"code": "6.5", "label_l1": "Performance", "label_l2": "Dati relativi ai premi"},
            {"code": "7", "label_l1": "Enti controllati", "label_l2": None},
            {"code": "8", "label_l1": "Attività e procedimenti", "label_l2": None},
            {"code": "9", "label_l1": "Provvedimenti", "label_l2": None},
            {"code": "10", "label_l1": "Bandi di gara e contratti", "label_l2": None},
            {"code": "11", "label_l1": "Sovvenzioni, contributi, sussidi, vantaggi economici", "label_l2": None},
            {"code": "12", "label_l1": "Bilanci", "label_l2": None},
            {"code": "12.1", "label_l1": "Bilanci", "label_l2": "Bilancio preventivo e consuntivo"},
            {"code": "12.2", "label_l1": "Bilanci", "label_l2": "Piano degli indicatori e risultati attesi di bilancio"},
            {"code": "13", "label_l1": "Beni immobili e gestione patrimonio", "label_l2": None},
            {"code": "14", "label_l1": "Controlli e rilievi sull'amministrazione", "label_l2": None},
            {"code": "15", "label_l1": "Servizi erogati", "label_l2": None},
            {"code": "16", "label_l1": "Pagamenti dell'amministrazione", "label_l2": None},
            {"code": "17", "label_l1": "Opere pubbliche", "label_l2": None},
            {"code": "18", "label_l1": "Informazioni ambientali", "label_l2": None},
            {"code": "19", "label_l1": "Altri contenuti", "label_l2": None},
            {"code": "19.1", "label_l1": "Altri contenuti", "label_l2": "Prevenzione della Corruzione"},
            {"code": "19.2", "label_l1": "Altri contenuti", "label_l2": "Accesso civico"},
            {"code": "19.3", "label_l1": "Altri contenuti", "label_l2": "Accessibilità e Catalogo dei dati, metadati e banche dati"},
            {"code": "19.4", "label_l1": "Altri contenuti", "label_l2": "Dati ulteriori"},
        ]

        doc = {
            "key": "tabella1",
            "sections": sections,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        await es.index(index="admin-config", id="tabella1", document=doc)
        logger.info("Tabella 1 seeded con %d sezioni", len(sections))
    except Exception as e:
        logger.warning(f"Tabella1 seed skip: {e}")
