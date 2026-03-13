"""
Routes NER: analisi testi italiani con SpaCy it_core_news_lg.

Endpoints:
  POST /api/ner/analyze            — analisi singolo testo
  POST /api/ner/analyze-batch      — analisi lista articoli, ordinata per pa_score
  GET  /api/ner/visualize          — HTML displacy per testo in query param
  POST /api/ner/pa-correlation     — score aggregato per una lista di articoli vs PA
  GET  /api/ner/health             — stato servizio + modello caricato
"""

from __future__ import annotations

import hashlib
from typing import Any

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import HTMLResponse
from loguru import logger
from pydantic import BaseModel, Field

from app.services import cache as cache_svc
from app.services.ner_engine import NEREngine

router = APIRouter()

# Viene iniettato da main.py dopo il caricamento del modello
_engine: NEREngine | None = None


def set_engine(engine: NEREngine) -> None:
    """Chiamato da main.py al termine del lifespan startup."""
    global _engine
    _engine = engine


def _get_engine() -> NEREngine:
    if _engine is None:
        # import lazy se non ancora iniettato (utile in test)
        from app.main import get_ner_engine
        return get_ner_engine()
    return _engine


# ------------------------------------------------------------------
# Schemi Pydantic
# ------------------------------------------------------------------


class AnalyzeRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=50_000)
    pa_name: str | None = Field(None, description="Nome della PA per calcolo pa_score")
    use_cache: bool = Field(True, description="Usa cache Redis se disponibile")


class Article(BaseModel):
    title: str = ""
    snippet: str = ""
    body: str = ""
    url: str = ""
    source: str = ""


class BatchRequest(BaseModel):
    articles: list[Article]
    pa_name: str | None = None
    use_cache: bool = True


class PACorrelationRequest(BaseModel):
    articles: list[Article]
    pa_name: str


# ------------------------------------------------------------------
# Endpoints
# ------------------------------------------------------------------


@router.get("/health")
async def health():
    engine = _get_engine()
    model_name = engine._nlp.meta.get("name", "unknown")
    lang = engine._nlp.meta.get("lang", "?")
    return {
        "status": "ok",
        "service": "ner-service-ms",
        "model": f"{lang}_{model_name}",
        "pipeline": engine._nlp.pipe_names,
    }


@router.post("/analyze")
async def analyze(req: AnalyzeRequest) -> dict[str, Any]:
    """Analizza un singolo testo e restituisce entità + pa_score + html displacy."""
    engine = _get_engine()

    cache_key = None
    if req.use_cache:
        text_hash = hashlib.md5(req.text.encode()).hexdigest()[:12]
        pa_slug = (req.pa_name or "none").lower().replace(" ", "_")
        cache_key = f"ner:{pa_slug}:{text_hash}"
        cached = cache_svc.cache_get(cache_key)
        if cached:
            return {**cached, "from_cache": True}

    result = engine.analyze(req.text, req.pa_name)

    if cache_key:
        cache_svc.cache_set(cache_key, result)

    return {**result, "from_cache": False}


@router.post("/analyze-batch")
async def analyze_batch(req: BatchRequest) -> dict[str, Any]:
    """
    Analizza una lista di articoli e li restituisce ordinati per pa_score decrescente.
    """
    engine = _get_engine()

    articles_dicts = [a.model_dump() for a in req.articles]
    enriched = engine.analyze_batch(articles_dicts, req.pa_name)

    return {
        "articles": enriched,
        "total": len(enriched),
        "pa_name": req.pa_name,
    }


@router.get("/visualize", response_class=HTMLResponse)
async def visualize(
    text: str = Query(..., min_length=1, max_length=10_000),
    pa_name: str | None = Query(None),
):
    """
    Restituisce una pagina HTML con la visualizzazione displacy del testo.
    Utile per debug e demo.
    """
    engine = _get_engine()
    result = engine.analyze(text, pa_name)

    html_body = result["displacy_html"]
    entity_rows = "".join(
        f"<tr><td>{e['text']}</td><td><b>{e['label']}</b></td><td>{e['description']}</td></tr>"
        for e in result["entities"]
    )

    page = f"""<!DOCTYPE html>
<html lang="it">
<head>
  <meta charset="UTF-8"/>
  <title>NER Visualizer — ner-service-ms</title>
  <style>
    body {{ font-family: sans-serif; margin: 2rem; }}
    .displacy-ent {{ border-radius: 4px; padding: 2px 4px; margin: 0 2px; }}
    table {{ border-collapse: collapse; margin-top:1rem; width:100%; }}
    th,td {{ border:1px solid #ccc; padding:6px 10px; text-align:left; }}
    th {{ background:#f0f0f0; }}
  </style>
</head>
<body>
  <h2>NER Visualizer</h2>
  {"<p><b>PA:</b> " + pa_name + f" &mdash; pa_score: {result['pa_score']}</p>" if pa_name else ""}
  <div>{html_body}</div>
  <h3>Entità rilevate ({len(result['entities'])})</h3>
  <table>
    <tr><th>Testo</th><th>Etichetta</th><th>Descrizione</th></tr>
    {entity_rows}
  </table>
</body>
</html>"""
    return HTMLResponse(content=page)


@router.post("/pa-correlation")
async def pa_correlation(req: PACorrelationRequest) -> dict[str, Any]:
    """
    Calcola uno score aggregato di correlazione tra la lista di articoli e la PA.
    Utile per decidere se un corpus di notizie è rilevante per un dato ente.

    Restituisce:
      - aggregate_score: media pesata dei pa_score
      - articles_relevant: articoli con pa_score > 0.3
      - top_entities: entità più frequenti nel corpus
    """
    engine = _get_engine()

    articles_dicts = [a.model_dump() for a in req.articles]
    enriched = engine.analyze_batch(articles_dicts, req.pa_name)

    scores = [a.get("pa_score") or 0.0 for a in enriched]
    aggregate = round(sum(scores) / len(scores), 4) if scores else 0.0

    relevant = [a for a in enriched if (a.get("pa_score") or 0.0) > 0.3]

    # Top entità per frequenza
    freq: dict[str, int] = {}
    for art in enriched:
        for ent in art.get("entities", []):
            key = f"{ent['text']} [{ent['label']}]"
            freq[key] = freq.get(key, 0) + 1
    top_entities = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:20]

    return {
        "pa_name": req.pa_name,
        "aggregate_score": aggregate,
        "total_articles": len(enriched),
        "articles_relevant": relevant,
        "relevant_count": len(relevant),
        "top_entities": [{"entity": k, "count": v} for k, v in top_entities],
    }
