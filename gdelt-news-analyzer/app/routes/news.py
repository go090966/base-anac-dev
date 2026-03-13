"""API routes for news intelligence endpoints - REDIS CACHE (NO PERSISTENCE)"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional, List
from loguru import logger
from app.models.schemas import (
    TimelineResponse, SentimentResponse, ArticlesResponse, 
    PredictionResponse, ArticleInfo, AiAnalysisResponse,
    RssArticle, RssScanResponse, RssScanSourceDetail
)
from app.services import SentimentAnalyzer, CorruptionPredictor
from app.services.newsdata_client import NewsDataClient
from app.services.google_news_client import GoogleNewsClient, clean_pa_name_for_search
from app.services.trafilatura_client import TrafilaturaClient, RSS_FEEDS
from app.services.redis_cache import RedisCache
from app.services.groq_sentiment import GroqSentimentService
from datetime import datetime
import asyncio
import uuid
import os
import httpx

router = APIRouter(prefix="/api/news", tags=["news"])

# Initialize services
newsdata_client = NewsDataClient()
google_news_client = GoogleNewsClient()
trafilatura_client = TrafilaturaClient(max_workers=4)
sentiment_analyzer = SentimentAnalyzer()
ml_predictor = CorruptionPredictor()
redis_cache = RedisCache()
groq_sentiment = GroqSentimentService()

# NOTE: DuckDB database NOT used
# Data is fetched from GDELT + NewsData.io, cached in Redis, and visualized only
# NO persistent storage to DuckDB - only temporary Redis cache

def _build_timeline_from_articles(articles: list, timespan: str) -> dict:
    """
    Build a timeline (grouped by day) from a flat list of article dicts.
    Returns dict with keys: dates, coverage_volume, articles_count, avg_tone_per_day.
    """
    from collections import defaultdict
    import math

    days = int(timespan.rstrip("d")) if timespan.endswith("d") else 90

    day_buckets: dict = defaultdict(list)
    for art in articles:
        raw_date = art.get("date") or art.get("seendate") or ""
        try:
            dt = datetime.fromisoformat(raw_date[:19])
            day_key = dt.strftime("%Y-%m-%d")
        except Exception:
            continue
        day_buckets[day_key].append(art.get("tone", 0.0) or 0.0)

    if not day_buckets:
        return {"dates": [], "coverage_volume": [], "articles_count": [], "avg_tone_per_day": []}

    sorted_days = sorted(day_buckets.keys())
    max_count = max(len(v) for v in day_buckets.values()) or 1

    dates = sorted_days
    articles_count = [len(day_buckets[d]) for d in sorted_days]
    coverage_volume = [round(len(day_buckets[d]) / max_count * 100, 2) for d in sorted_days]
    avg_tone_per_day = [
        round(sum(day_buckets[d]) / len(day_buckets[d]), 4) if day_buckets[d] else 0.0
        for d in sorted_days
    ]

    return {
        "dates": dates,
        "coverage_volume": coverage_volume,
        "articles_count": articles_count,
        "avg_tone_per_day": avg_tone_per_day,
    }


@router.get("/timeline", response_model=TimelineResponse)
async def get_news_timeline(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    timespan: str = Query("90d", description="Time period (e.g., '90d', '1m', '3m')"),
    pa_name: str = Query("", description="PA name to use for GDELT search"),
    keywords: Optional[List[str]] = Query(None, description="Custom keywords to search")
):
    """
    Get news coverage timeline for selected PA.
    Timeline is derived from articles (GDELT + NewsData.io) — no extra API call.
    """
    try:
        logger.info(f"Timeline request for PA: {codice_fiscale_sa}")

        # ── Check Redis cache ────────────────────────────────────────
        cached = redis_cache.get_timeline(codice_fiscale_sa, timespan)
        if cached:
            logger.info(f"✓ Timeline found in Redis cache for {codice_fiscale_sa}")
            return TimelineResponse(**cached)

        # ── Resolve PA name ──────────────────────────────────────────
        pa_name = pa_name or "Italia"
        pa_name = clean_pa_name_for_search(pa_name)

        # ── Re-use cached articles if already available ──────────────
        cached_articles = redis_cache.get_articles(codice_fiscale_sa, timespan)
        if cached_articles:
            articles = cached_articles
            logger.info(f"Building timeline from {len(articles)} cached articles")
        else:
            # Solo NewsData — GDELT è chiamato esclusivamente da /articles e cachato
            nd_result = await newsdata_client.search_articles(pa_name, timespan, max_records=50)
            articles = nd_result.get("articles", []) if nd_result.get("success") else []
            logger.info(f"Timeline (no cache): NewsData={len(articles)} articoli")

        tl = _build_timeline_from_articles(articles, timespan)

        response = TimelineResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            timespan=timespan,
            dates=tl["dates"],
            coverage_volume=tl["coverage_volume"],
            articles_count=tl["articles_count"],
            avg_tone_per_day=tl["avg_tone_per_day"],
        )

        redis_cache.cache_timeline(codice_fiscale_sa, timespan, response.dict())
        logger.info(f"✓ Cached timeline ({len(tl['dates'])} days) for {codice_fiscale_sa}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Timeline error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sentiment", response_model=SentimentResponse)
async def get_sentiment_analysis(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    timespan: str = Query("90d", description="Time period"),
    pa_name: str = Query("", description="PA name to use for search")
):
    """
    Sentiment analysis via NewsData.io + Groq LLM.
    Flusso:
      1. Cerca in cache Redis
      2. NewsData.io: query ampia corruzione, filtra per PA
      3. Groq: analisi semantica su titoli/snippet → tone score reale
      4. Fallback locale se Groq non disponibile
    """
    try:
        logger.info(f"Sentiment analysis (Groq) per PA: {codice_fiscale_sa}")

        cached = redis_cache.get_sentiment(codice_fiscale_sa, timespan)
        if cached:
            logger.info(f"✓ Sentiment from Redis cache for {codice_fiscale_sa}")
            return SentimentResponse(**cached)

        # Risolvi nome PA
        resolved_name = pa_name or "Italia"

        # ── 1. Recupera articoli: cache _v2 → NewsData.io ─────────────────
        articles = (
            redis_cache.get_articles(codice_fiscale_sa, f"{timespan}_v2")
            or redis_cache.get_articles(codice_fiscale_sa, timespan)
        )
        if articles:
            logger.info(f"Sentiment: {len(articles)} articoli dalla cache")
        else:
            nd_result = await newsdata_client.search_articles(resolved_name, timespan, max_records=40)
            articles = nd_result.get("articles", []) if nd_result.get("success") else []
            logger.info(f"Sentiment: NewsData.io → {len(articles)} articoli per '{resolved_name}'")

        # ── 2. Analisi Groq ────────────────────────────────────────────────
        if articles:
            groq_result = await groq_sentiment.analyze(resolved_name, articles)
        else:
            groq_result = None

        if groq_result:
            logger.info(f"✓ Groq sentiment: tone={groq_result['avg_tone']}, articoli={groq_result['total_articles']}")
            response = SentimentResponse(
                codice_fiscale_sa=codice_fiscale_sa,
                avg_tone=groq_result["avg_tone"],
                tone_distribution=groq_result["tone_distribution"],
                top_themes=groq_result["top_themes"],
                top_keywords=groq_result["top_keywords"],
                coverage_trend=groq_result["coverage_trend"],
                total_articles=groq_result["total_articles"],
                analysis_period=timespan
            )
        else:
            # Fallback: analisi locale con keyword-based sentiment_analyzer
            logger.info("Groq non disponibile, fallback su sentiment_analyzer locale")
            all_for_sentiment = [{"title": a.get("title", ""), "text": ""} for a in articles]
            if all_for_sentiment:
                analyzed = sentiment_analyzer.analyze_batch(all_for_sentiment)
                agg = sentiment_analyzer.aggregate_sentiment(analyzed)
                trend = sentiment_analyzer.get_coverage_trend(analyzed)
            else:
                agg = {"avg_tone": 0, "tone_distribution": {}, "top_themes": [], "top_keywords": [], "total_articles": 0}
                trend = "Stabile"
            response = SentimentResponse(
                codice_fiscale_sa=codice_fiscale_sa,
                avg_tone=agg["avg_tone"],
                tone_distribution=agg["tone_distribution"],
                top_themes=agg["top_themes"],
                top_keywords=agg["top_keywords"],
                coverage_trend=trend,
                total_articles=agg["total_articles"],
                analysis_period=timespan
            )

        # Cacha solo se abbiamo dati reali
        if response.total_articles > 0:
            redis_cache.cache_sentiment(codice_fiscale_sa, timespan, response.dict())
            logger.info(f"✓ Sentiment cachato per {codice_fiscale_sa}")
        return response

    except Exception as e:
        logger.error(f"Sentiment error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ai-analysis", response_model=AiAnalysisResponse)
async def get_ai_analysis(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    pa_name: str = Query("", description="PA name"),
    timespan: str = Query("90d", description="Time period"),
):
    """
    Deep AI analysis of media sentiment for a PA using Groq (llama-3.3-70b-versatile).
    Produces a structured 10-point reasoning based on articles, tones, themes and keywords.
    Results cached in Redis for 2 hours.
    """
    try:
        logger.info(f"AI analysis requested for PA: {codice_fiscale_sa}")

        # ── Check Redis cache first ──────────────────────────────────
        cached = redis_cache.get_ai_analysis(codice_fiscale_sa, timespan)
        if cached:
            logger.info(f"✓ AI analysis cache hit for {codice_fiscale_sa}")
            return AiAnalysisResponse(**cached)

        groq_key = os.getenv("GROQ_API_KEY", "")
        if not groq_key:
            raise HTTPException(status_code=503, detail="GROQ_API_KEY non configurata")

        # ── Resolve PA name ──────────────────────────────────────────
        resolved_name = pa_name or codice_fiscale_sa
        resolved_name = clean_pa_name_for_search(resolved_name)

        # ── Gather data from cache ───────────────────────────────────
        # /articles endpoint caches with suffix "_v2"; try both keys
        articles_raw = (
            redis_cache.get_articles(codice_fiscale_sa, f"{timespan}_v2")
            or redis_cache.get_articles(codice_fiscale_sa, timespan)
            or []
        )
        sentiment_raw = redis_cache.get_sentiment(codice_fiscale_sa, timespan) or {}

        # Se gli articoli non sono in cache, fetchiamo direttamente da Google News
        if not articles_raw:
            logger.info(f"Articles cache miss per AI analysis — fetching from Google News per '{resolved_name}'")
            try:
                gn_result = await google_news_client.search_articles(resolved_name, max_records=60, timespan=timespan)
                articles_raw = gn_result.get("articles", []) if isinstance(gn_result, dict) and gn_result.get("success") else []
                if articles_raw:
                    redis_cache.cache_articles(codice_fiscale_sa, f"{timespan}_v2", articles_raw)
                    logger.info(f"Fetched {len(articles_raw)} articoli per AI analysis e cachati")
            except Exception as fetch_err:
                logger.warning(f"Fallback fetch articoli fallito: {fetch_err}")
                articles_raw = []

        # Build compact article digest as supplementary context (max 20 titles)
        article_context = ""
        if articles_raw:
            titles = [
                f"- {a.get('title', '').strip()}"
                for a in articles_raw[:20]
                if a.get("title")
            ]
            if titles:
                article_context = "NOTIZIE RECENTI (contesto supplementare):\n" + "\n".join(titles)

        avg_tone = sentiment_raw.get("avg_tone", 0)
        themes = ", ".join(sentiment_raw.get("top_themes", [])[:6]) or ""
        keywords = ", ".join(sentiment_raw.get("top_keywords", [])[:8]) or ""
        days = timespan.rstrip("d")

        context_block = ""
        if themes:
            context_block += f"- Temi ricorrenti nelle notizie: {themes}\n"
        if keywords:
            context_block += f"- Parole chiave: {keywords}\n"
        if article_context:
            context_block += f"\n{article_context}\n"

        prompt = f"""Sei un esperto analista di social media e sentiment analysis, specializzato nella percezione pubblica degli enti italiani su piattaforme come Reddit, Twitter/X, e forum italiani.

Il tuo compito è analizzare il sentiment e la percezione dell'ente pubblico italiano "{resolved_name}" nelle discussioni online degli ultimi {days} giorni, con particolare attenzione a Reddit (r/italy, r/italiadollaro, r/politicaitaliana, r/anticorruzione, r/burocrazia) e ai social media italiani.

{context_block}
Basandoti sulla tua conoscenza delle discussioni Reddit e dei social media italiani in merito a corruzione, appalti pubblici, trasparenza e scandali nella pubblica amministrazione, produci un'analisi del sentiment online in ESATTAMENTE 10 punti numerati.

Ogni punto deve essere una frase autonoma e concreta di 1-2 righe. Copri questi aspetti:
1. Tono prevalente e percezione generale dell'ente nelle discussioni Reddit/social media
2. Principali temi discussi dagli utenti (appalti, corruzione, trasparenza, efficienza)
3. Tipo di utenti e comunità che discutono di questo ente (cittadini, attivisti, addetti ai lavori)
4. Critiche ricorrenti espresse nei thread Reddit riguardo a questo ente
5. Presenza di segnalazioni, whistleblowing o denunce emerse online
6. Confronto del sentiment Reddit con quello mediatico tradizionale (giornali/TV)
7. Narrativa dominante: quali eventi o notizie generano più engagement e discussione
8. Differenze di sentiment tra comunità diverse (Reddit vs Twitter/X vs forum specializzati)
9. Segnali di rischio reputazionale: trend negativi, virality di contenuti critici, campagne di pressione
10. Valutazione del rischio reputazionale complessivo e raccomandazioni per il monitoraggio

Rispondi SOLO con i 10 punti numerati, in italiano, con tono analitico e professionale.
Non aggiungere introduzioni, titoli o conclusioni fuori dai 10 punti."""

        # ── Call Groq API ────────────────────────────────────────────
        logger.info(f"Chiamata Groq per Reddit sentiment analysis di '{resolved_name}'")
        model = "llama-3.3-70b-versatile"
        async with httpx.AsyncClient(timeout=45.0) as client:
            resp = await client.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {groq_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.4,
                    "max_tokens": 1400,
                },
            )
        resp.raise_for_status()
        raw_text: str = resp.json()["choices"][0]["message"]["content"].strip()

        # ── Parse the 10 lines ───────────────────────────────────────
        lines = []
        for raw_line in raw_text.split("\n"):
            stripped = raw_line.strip()
            if not stripped:
                continue
            # Remove leading "N. " or "N) " numbering
            import re
            cleaned = re.sub(r"^\d+[\.\)]\s*", "", stripped)
            if cleaned:
                lines.append(cleaned)
        lines = lines[:10]  # Ensure max 10
        while len(lines) < 10:
            lines.append("")

        # ── Derive verdict and risk level from tone ──────────────────
        if avg_tone <= -5:
            verdict, risk = "critico", "alto"
        elif avg_tone <= -2:
            verdict, risk = "misto", "medio"
        elif avg_tone <= 2:
            verdict, risk = "neutro", "basso"
        else:
            verdict, risk = "positivo", "basso"

        response = AiAnalysisResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            pa_name=resolved_name,
            timespan=timespan,
            lines=lines,
            sentiment_verdict=verdict,
            risk_level=risk,
            generated_at=datetime.utcnow().isoformat(),
            model_used=model,
        )

        redis_cache.cache_ai_analysis(codice_fiscale_sa, timespan, response.dict())
        logger.info(f"✓ AI analysis generated and cached for {codice_fiscale_sa}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"AI analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/articles", response_model=ArticlesResponse)
async def get_articles(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    limit: int = Query(20, ge=1, le=200, description="Max articles per page"),
    days: int = Query(90, ge=1, le=365, description="Look back period in days"),
    pa_name: str = Query("", description="PA name to use for search"),
    page: int = Query(1, ge=1, description="Page number (1-based)"),
):
    """
    Get recent articles mentioning selected PA with risk keywords.
    Sources: NewsData.io + Google News — always fetched in parallel.
    Supports pagination via `page` parameter (page_size = `limit`).
    """
    try:
        logger.info(f"Articles query for PA: {codice_fiscale_sa}, page: {page}, limit: {limit}")

        timespan = f"{days}d"
        cache_key_suffix = f"{timespan}_v2"  # v2 = solo Google News, query con nome PA quotato

        # ── Cache check (full list) ──────────────────────────────────
        cached = redis_cache.get_articles(codice_fiscale_sa, cache_key_suffix)
        if cached:
            logger.info(f"✓ Articles cache hit for {codice_fiscale_sa} ({len(cached)} total)")
            all_articles = cached
        else:
            # ── Risolvi nome PA ──────────────────────────────────────
            # Usa il nome esatto inviato dal frontend; normalizzazione minimale
            # solo per rimuovere notazioni puntate (A.N.AC. → ANAC).
            # NON usare normalize_pa_name(): quella funzione è per GDELT e
            # rimuove sigle maiuscole come ANAC che invece servono qui.
            if not pa_name:
                raise HTTPException(status_code=400, detail="pa_name obbligatorio per la ricerca articoli")
            resolved = clean_pa_name_for_search(pa_name)
            logger.info(f"Google News search — PA: '{resolved}' (originale: '{pa_name}')")

            # ── Fetch solo Google News (NewsData rimossa — bassa pertinenza) ──
            gn_result = await google_news_client.search_articles(
                resolved, max_records=120, timespan=timespan
            )
            gn_raw = gn_result.get("articles", []) if isinstance(gn_result, dict) and gn_result.get("success") else []
            logger.info(f"GoogleNews: {len(gn_raw)} articoli per '{resolved}'")

            # ── Deduplica ────────────────────────────────────────────
            seen_urls: set = set()
            merged: list = []
            for article in gn_raw:
                key = (article.get("url") or article.get("title", "")[:80]).strip()
                if key and key not in seen_urls:
                    seen_urls.add(key)
                    merged.append(article)

            merged.sort(key=lambda a: a.get("date") or "", reverse=True)

            all_articles = [
                {**{k: v for k, v in a.items() if k != "_source"},
                 "news_source": a.get("_source", a.get("news_source", "newsdata"))}
                for a in merged
            ]

            redis_cache.cache_articles(codice_fiscale_sa, cache_key_suffix, all_articles)
            logger.info(f"✓ Cached {len(all_articles)} articles (merged) for {codice_fiscale_sa}")

        # ── Paginate ─────────────────────────────────────────────────
        total = len(all_articles)
        start = (page - 1) * limit
        end = start + limit
        page_articles = all_articles[start:end]
        has_more = end < total

        article_list = [ArticleInfo(**a) for a in page_articles]

        return ArticlesResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            articles=article_list,
            total_found=total,
            period=f"{days}d",
            page=page,
            page_size=limit,
            has_more=has_more,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Articles error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/predict", response_model=PredictionResponse)
async def predict_corruption_index(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    days: int = Query(90, ge=7, le=365, description="Analysis period in days"),
    pa_name: str = Query("", description="PA name to use for GDELT search")
):
    """
    Predict corruption index for PA based on news sentiment
    Uses ML model trained on historical awards data + sentiment
    
    NOTE: Data is processed in-memory and NOT persisted to database
    """
    try:
        logger.info(f"Prediction request for PA: {codice_fiscale_sa} (NO PERSISTENCE)")
        
        timespan = f"{days}d"
        
        # Use provided pa_name if not in static mapping
        pa_name = pa_name or "Italia"
        pa_name = clean_pa_name_for_search(pa_name)

        # Recupera articoli da Google News (GDELT rimosso — non indicizza PA italiane)
        gn_result = await google_news_client.search_articles(pa_name, max_records=60, timespan=timespan)
        articles = gn_result.get("articles", []) if isinstance(gn_result, dict) and gn_result.get("success") else []
        
        # NOTE: NOT reading from database statistics
        # stats = news_store.get_statistics(codice_fiscale_sa, days)  <-- DISABLED
        
        if not articles:
            logger.warning(f"No articles found for PA {codice_fiscale_sa}")
            raise HTTPException(status_code=404, detail="No articles found for this PA")
        
        # Calculate sentiment in-memory
        analyzed = sentiment_analyzer.analyze_batch([
            {
                "title": a.get("title", ""),
                "text": ""
            } for a in articles
        ])
        
        agg_sentiment = sentiment_analyzer.aggregate_sentiment(analyzed)
        
        # Prepare features for prediction
        sentiment_features = {
            "sentiment_score": agg_sentiment["avg_tone"],
            "keyword_frequency": agg_sentiment["total_articles"],
            "tone_volatility": 0.5,  # Placeholder
            "coverage_change": 0.0,   # Would need historical comparison
            "historical_correlation": 0.5  # Default correlation
        }
        
        # Make prediction
        prediction = ml_predictor.predict(sentiment_features)
        
        if not prediction.get("success"):
            raise HTTPException(status_code=500, detail="Prediction failed")
        
        # Cache prediction in Redis
        redis_cache.cache_prediction(codice_fiscale_sa, prediction)
        logger.info(f"✓ Cached prediction in Redis for {codice_fiscale_sa}")
        
        response = PredictionResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            predicted_ci=prediction["predicted_ci"],
            confidence=prediction["confidence"],
            drivers=prediction["drivers"],
            interpretation=prediction["interpretation"],
            warning=prediction["warning"],
            model_version=prediction["model_version"],
            last_updated=datetime.now()
        )
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/publish")
async def publish_news_analysis(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    data_type: Optional[str] = Query("all", description="Type of data: all, timeline, sentiment, articles, prediction")
):
    """
    Create a publication with extracted news analysis data
    Returns publication ID for sharing and export
    
    NOTE: Publications are cached in Redis for 24 hours
    """
    try:
        logger.info(f"Publishing news analysis for PA: {codice_fiscale_sa}")
        
        publication_id = str(uuid.uuid4())
        
        # Gather data from cache
        publication_data = {
            "id": publication_id,
            "pa_code": codice_fiscale_sa,
            "created_at": datetime.now().isoformat(),
            "data_type": data_type,
            "contents": {}
        }
        
        # Load from cache or fetch fresh
        if data_type in ["all", "timeline"]:
            timeline = redis_cache.get_timeline(codice_fiscale_sa)
            if timeline:
                publication_data["contents"]["timeline"] = timeline
                logger.info(f"✓ Included timeline in publication")
        
        if data_type in ["all", "sentiment"]:
            sentiment = redis_cache.get_sentiment(codice_fiscale_sa)
            if sentiment:
                publication_data["contents"]["sentiment"] = sentiment
                logger.info(f"✓ Included sentiment in publication")
        
        if data_type in ["all", "articles"]:
            articles = redis_cache.get_articles(codice_fiscale_sa)
            if articles:
                publication_data["contents"]["articles"] = articles
                logger.info(f"✓ Included articles in publication")
        
        if data_type in ["all", "prediction"]:
            prediction = redis_cache.get_prediction(codice_fiscale_sa)
            if prediction:
                publication_data["contents"]["prediction"] = prediction
                logger.info(f"✓ Included prediction in publication")
        
        # Cache publication data
        redis_cache.cache_publication(codice_fiscale_sa, publication_id, publication_data)
        logger.info(f"✓ Publication {publication_id} created and cached")
        
        return {
            "status": "success",
            "publication_id": publication_id,
            "pa_code": codice_fiscale_sa,
            "created_at": publication_data["created_at"],
            "data_type": data_type,
            "num_sections": len(publication_data["contents"]),
            "view_url": f"/api/news/publication/{publication_id}",
            "export_url": f"/api/news/publication/{publication_id}/export"
        }
    
    except Exception as e:
        logger.error(f"Publish error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/publication/{publication_id}")
async def get_publication(publication_id: str):
    """
    Retrieve a cached publication by ID
    
    NOTE: Publications are available for 24 hours
    """
    try:
        # Scan all publication keys to find the one matching this ID
        # (pa_code is not known at retrieval time)
        pub = None
        if redis_cache.connected:
            matching_keys = redis_cache.client.keys(f"publication:*:{publication_id}")
            if matching_keys:
                raw = redis_cache.client.get(matching_keys[0])
                if raw:
                    import json as _json
                    pub = _json.loads(raw)
        else:
            # In-memory fallback: search all keys
            for key, entry in redis_cache.memory_cache.items():
                if key.endswith(f":{publication_id}") and key.startswith("publication:"):
                    from datetime import datetime as _dt
                    if _dt.now() < entry["expires"]:
                        import json as _json
                        pub = _json.loads(entry["data"])
                        break

        if not pub:
            raise HTTPException(status_code=404, detail="Publication not found or expired")

        logger.info(f"✓ Retrieved publication {publication_id}")
        return pub

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get publication error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cache/stats")
async def get_cache_stats():
    """
    Get Redis cache statistics and operational info
    """
    try:
        stats = redis_cache.get_cache_stats()
        logger.info(f"Cache stats: {stats}")
        return {
            "status": "operational",
            "cache": stats,
            "endpoints": {
                "timeline": "/api/news/timeline",
                "sentiment": "/api/news/sentiment",
                "articles": "/api/news/articles",
                "prediction": "/api/news/predict",
                "publish": "/api/news/publish",
                "health": "/api/news/health"
            }
        }
    
    except Exception as e:
        logger.error(f"Cache stats error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/cache/{codice_fiscale_sa}")
async def clear_pa_cache(codice_fiscale_sa: str):
    """
    Clear all cached data for a specific PA
    """
    try:
        cleared = redis_cache.clear_pa_cache(codice_fiscale_sa)
        
        if cleared:
            logger.info(f"✓ Cleared cache for {codice_fiscale_sa}")
            return {
                "status": "success",
                "message": f"Cache cleared for PA {codice_fiscale_sa}"
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to clear cache")
    
    except Exception as e:
        logger.error(f"Clear cache error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "gdelt-news-analyzer",
        "persistence": "disabled - data visualization only",
        "ml_model": "trained" if ml_predictor.is_trained else "untrained"
    }


@router.get("/rss-scan", response_model=RssScanResponse)
async def rss_scan(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    pa_name: str = Query("", description="PA name da cercare negli articoli"),
    max_per_feed: int = Query(15, ge=1, le=50, description="Max articoli per feed"),
    days_back: int = Query(14, ge=1, le=90, description="Filtra articoli degli ultimi N giorni"),
    force_refresh: bool = Query(False, description="Ignora cache e rifai la scansione"),
):
    """
    Scansiona feed RSS di fonti italiane rilevanti (ANSA, IlFatto, Repubblica, ecc.)
    ed estrae il testo completo degli articoli che citano la PA selezionata
    O che contengono keyword di corruzione/appalti.
    Usa Trafilatura per l'estrazione full-text.
    Risultati cachati 30 minuti.
    """
    try:
        if not pa_name:
            raise HTTPException(status_code=400, detail="pa_name obbligatorio")

        cleaned_name = clean_pa_name_for_search(pa_name)
        cache_key = f"rss:{codice_fiscale_sa}:{cleaned_name.lower().replace(' ', '_')}:d{days_back}:n{max_per_feed}"

        # ── Cache check ──────────────────────────────────────────────
        if not force_refresh and redis_cache.connected:
            cached_raw = redis_cache.client.get(cache_key)
            if cached_raw:
                import json as _json
                cached_data = _json.loads(cached_raw)
                cached_data["cached"] = True
                logger.info(f"✓ RSS scan cache hit per {codice_fiscale_sa}")
                return RssScanResponse(**cached_data)

        logger.info(f"RSS scan avviato per PA: '{cleaned_name}' ({codice_fiscale_sa})")

        # ── Scansione asincrona dei feed ─────────────────────────────
        result = await trafilatura_client.scan_feeds_async(
            pa_name=cleaned_name,
            max_per_feed=max_per_feed,
            days_back=days_back,
        )

        articles = [RssArticle(**a) for a in result["articles"]]
        sources_detail = [RssScanSourceDetail(**s) for s in result["sources_detail"]]
        scanned_at = datetime.utcnow().isoformat()

        response = RssScanResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            pa_name=cleaned_name,
            articles=articles,
            sources_scanned=result["sources_scanned"],
            extracted_count=result["extracted_count"],
            scan_time_s=result["scan_time_s"],
            sources_detail=sources_detail,
            cached=False,
            scanned_at=scanned_at,
        )

        # Cache 30 min
        if redis_cache.connected:
            try:
                import json as _json
                redis_cache.client.setex(cache_key, 1800, _json.dumps(response.dict()))
            except Exception as cache_err:
                logger.warning(f"RSS cache write skipped: {cache_err}")
        logger.info(
            f"✓ RSS scan completato: {len(articles)} articoli "
            f"in {result['scan_time_s']}s per '{cleaned_name}'"
        )
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"RSS scan error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
