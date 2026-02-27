"""Analysis Service — analisi compliance, completezza e bilancio."""
import logging
import os
import re
from contextlib import asynccontextmanager
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .models import AnalysisRequest, ComplianceResult, BilanciResult, SchemaEvalResult

logger = logging.getLogger(__name__)

COLLECTION_SERVICE_URL = os.getenv("COLLECTION_SERVICE_URL", "http://collection-service:8005")
TREE_SERVICE_URL = os.getenv("TREE_SERVICE_URL", "http://tree-service:8009")
LLM_GATEWAY_URL = os.getenv("LLM_GATEWAY_URL", "http://llm-gateway:8008")

http_client: Optional[httpx.AsyncClient] = None

# Sezioni obbligatorie d.lgs. 33/2013
REQUIRED_SECTIONS = [
    "Disposizioni generali",
    "Organizzazione",
    "Consulenti e collaboratori",
    "Personale",
    "Bandi di concorso",
    "Performance",
    "Enti controllati",
    "Attività e procedimenti",
    "Provvedimenti",
    "Bandi di gara e contratti",
    "Sovvenzioni, contributi, sussidi, vantaggi economici",
    "Bilanci",
    "Beni immobili e gestione patrimonio",
    "Controlli e rilievi sull'amministrazione",
    "Servizi erogati",
    "Pagamenti dell'amministrazione",
    "Opere pubbliche",
    "Informazioni ambientali",
    "Altri contenuti",
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    global http_client
    http_client = httpx.AsyncClient(timeout=60)
    yield
    await http_client.aclose()


app = FastAPI(
    title="Analysis Service",
    version="1.0.0",
    lifespan=lifespan,
    root_path="/api/analysis",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/analysis/health")
async def health():
    return {"status": "ok", "service": "analysis-service"}


@app.post("/api/analysis/compliance")
async def analyze_compliance(body: AnalysisRequest):
    """Analisi compliance d.lgs. 33/2013 per una collezione."""
    entries = await _fetch_entries(body.collection_id)

    # Raccogli sezioni coperte
    covered_sections = set()
    covered_details = []

    for entry in entries:
        sm = entry.get("structure_metadata") or {}
        l1 = sm.get("at_section_l1")
        if l1:
            covered_sections.add(l1)
            covered_details.append({
                "section": l1,
                "subsection": sm.get("at_section_l2"),
                "url": entry.get("original_url"),
                "filename": entry.get("filename"),
                "confidence": sm.get("confidence", 0),
            })

    missing = [
        {"section": s, "required": True}
        for s in REQUIRED_SECTIONS
        if s not in covered_sections
    ]

    coverage = (len(covered_sections) / len(REQUIRED_SECTIONS) * 100) if REQUIRED_SECTIONS else 0

    return ComplianceResult(
        total_sections=len(REQUIRED_SECTIONS),
        covered_sections=len(covered_sections),
        coverage_pct=round(coverage, 1),
        missing_sections=missing,
        covered_details=covered_details,
    )


@app.post("/api/analysis/bilancio")
async def analyze_bilancio(body: AnalysisRequest):
    """Analisi documenti di bilancio nella collezione."""
    entries = await _fetch_entries(body.collection_id)

    bilancio_keywords = ["bilancio", "budget", "consuntivo", "preventivo", "rendiconto"]
    bilancio_docs = []
    years = set()

    for entry in entries:
        text = f"{entry.get('filename', '')} {entry.get('original_url', '')}".lower()
        if any(kw in text for kw in bilancio_keywords):
            # Cerca anno nel filename/url
            year_match = re.findall(r'20[0-2]\d', text)
            doc_years = [int(y) for y in year_match]
            years.update(doc_years)

            bilancio_docs.append({
                "url": entry.get("original_url"),
                "filename": entry.get("filename"),
                "extension": entry.get("extension"),
                "years": doc_years,
                "section": (entry.get("structure_metadata") or {}).get("at_section_l1"),
            })

    # Score completezza: 1 punto per anno coperto negli ultimi 5 anni
    import datetime
    current_year = datetime.datetime.now().year
    recent_years = set(range(current_year - 4, current_year + 1))
    covered_recent = years & recent_years
    completeness = (len(covered_recent) / len(recent_years) * 100) if recent_years else 0

    return BilanciResult(
        found=len(bilancio_docs) > 0,
        documents=bilancio_docs,
        years_covered=sorted(years),
        completeness_score=round(completeness, 1),
    )


@app.post("/api/analysis/schema-eval")
async def evaluate_schema(body: AnalysisRequest):
    """Valutazione schema AT: struttura, completezza metadati, aggiornamento."""
    entries = await _fetch_entries(body.collection_id)

    issues = []
    score = 100.0
    recommendations = []

    if not entries:
        return SchemaEvalResult(
            score=0,
            issues=[{"type": "empty", "message": "Nessun entry nella collezione"}],
            recommendations=["Avvia discovery per popolare la collezione"],
        )

    total = len(entries)

    # Check 1: Percentuale classificata
    classified = sum(1 for e in entries if (e.get("structure_metadata") or {}).get("at_section_l1"))
    class_pct = classified / total * 100
    if class_pct < 50:
        penalty = 20
        score -= penalty
        issues.append({
            "type": "low_classification",
            "message": f"Solo {class_pct:.0f}% delle URL è classificata",
            "severity": "high",
        })
        recommendations.append("Eseguire classificazione d.lgs. 33/2013")

    # Check 2: Percentuale con metadati HTTP
    http_enriched = sum(1 for e in entries if e.get("http_metadata"))
    http_pct = http_enriched / total * 100
    if http_pct < 50:
        score -= 15
        issues.append({
            "type": "low_http_metadata",
            "message": f"Solo {http_pct:.0f}% ha metadati HTTP",
            "severity": "medium",
        })
        recommendations.append("Eseguire enrichment HTTP per ottenere metadata di rete")

    # Check 3: Percentuale con metadati file
    file_enriched = sum(1 for e in entries if e.get("file_metadata"))
    file_pct = file_enriched / total * 100
    if file_pct < 30:
        score -= 10
        issues.append({
            "type": "low_file_metadata",
            "message": f"Solo {file_pct:.0f}% ha metadati file estratti",
            "severity": "medium",
        })
        recommendations.append("Eseguire enrichment file (full) per estrarre metadati dai documenti")

    # Check 4: Diversità formati
    extensions = set(e.get("extension") for e in entries if e.get("extension"))
    if len(extensions) < 2:
        score -= 5
        issues.append({
            "type": "low_format_diversity",
            "message": f"Solo {len(extensions)} formato/i trovato/i: {', '.join(extensions)}",
            "severity": "low",
        })

    # Check 5: Dimensione collezione
    if total < 10:
        score -= 10
        issues.append({
            "type": "small_collection",
            "message": f"Collezione molto piccola ({total} entries)",
            "severity": "medium",
        })
        recommendations.append("Verificare che il root_url sia corretto e ripetere discovery")

    return SchemaEvalResult(
        score=max(0, round(score, 1)),
        max_score=100,
        issues=issues,
        recommendations=recommendations,
    )


@app.post("/api/analysis/ai-summary")
async def ai_summary(body: AnalysisRequest):
    """Genera un riassunto AI della collezione (richiede llm-gateway)."""
    entries = await _fetch_entries(body.collection_id)

    # Prepara contesto
    context_lines = []
    for e in entries[:50]:  # Limita a 50 entries
        line = f"- {e.get('filename', 'N/A')} ({e.get('extension', '?')}) → {(e.get('structure_metadata') or {}).get('at_section_l1', 'non classificato')}"
        context_lines.append(line)

    prompt = f"""Analizza questa collezione di documenti di Amministrazione Trasparente.
Numero totale documenti: {len(entries)}

Documenti (primi 50):
{chr(10).join(context_lines)}

Fornisci:
1. Un riassunto della collezione (2-3 frasi)
2. Principali punti di forza
3. Principali lacune
4. Raccomandazioni per migliorare la compliance"""

    try:
        resp = await http_client.post(
            f"{LLM_GATEWAY_URL}/api/llm/generate",
            json={"prompt": prompt, "max_tokens": 1000},
        )
        if resp.status_code == 200:
            return resp.json()
        return {"error": "LLM non disponibile", "prompt": prompt}
    except Exception as e:
        return {"error": str(e), "prompt": prompt}


async def _fetch_entries(collection_id: str) -> list[dict]:
    """Carica entries di una collezione dal collection-service."""
    resp = await http_client.get(
        f"{COLLECTION_SERVICE_URL}/api/collections/{collection_id}/entries",
        params={"size": 5000},
    )
    if resp.status_code != 200:
        raise HTTPException(404, f"Collezione {collection_id} non trovata")
    data = resp.json()
    return data.get("entries", [])
