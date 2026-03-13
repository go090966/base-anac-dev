"""NewsData.io API client service
NewsData.io provides Italian-language news with built-in sentiment scores.
Free tier: 200 credits/day, latest news endpoint only.
Docs: https://newsdata.io/documentation
"""
import httpx
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from loguru import logger
from app.config import NEWSDATA_API_KEY, NEWSDATA_API_BASE, NEWSDATA_TIMEOUT


class NewsDataClient:
    """Client for NewsData.io API - focuses on Italian-language sources"""

    def __init__(self):
        self.api_key = NEWSDATA_API_KEY
        self.base_url = NEWSDATA_API_BASE
        self.timeout = NEWSDATA_TIMEOUT
        self.enabled = bool(self.api_key and self.api_key.strip() not in ("", "your_newsdata_api_key_here"))

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    # Parole chiave rilevanti per filtrare articoli post-fetch
    RELEVANCE_KEYWORDS = [
        # corruzione
        "corruzione", "corrotto", "tangente", "tangenti", "bustarella",
        "concussione", "peculato", "malversazione", "mazzetta",
        "abuso d'ufficio", "traffico di influenze",
        # appalti / contratti pubblici
        "appalto", "appalti", "gara d'appalto", "contratto pubblico",
        "contratti pubblici", "aggiudicazione", "stazione appaltante",
        "subappalto", "bando di gara", "affidamento", "cig",
        # indagini / crimini
        "inchiesta", "indagine", "sequestro", "arresto", "arrestato",
        "rinvio a giudizio", "condanna", "processo", "reato", "illecito",
        "irregolarità", "frode", "truffa", "riciclaggio", "infiltrazione",
        "misura cautelare", "operazione antimafia", "mafia",
        # anticorruzione / PA
        "anticorruzione", "anac", "trasparenza", "pubblica amministrazione",
        "funzionario", "dirigente pubblico", "magistratura", "procura",
        # English (per articoli GDELT)
        "corruption", "procurement", "bribery", "kickback", "fraud",
        "investigation", "arrest", "indictment",
    ]

    def _is_relevant(self, article: dict) -> bool:
        """Torna True se titolo/descrizione/keywords contiene almeno un keyword rilevante."""
        text = " ".join([
            (article.get("title") or ""),
            (article.get("description") or ""),
            (article.get("text") or ""),
            " ".join(article.get("keywords") or []),
        ]).lower()
        return any(kw in text for kw in self.RELEVANCE_KEYWORDS)

    def _build_query(self, pa_name: str) -> str:
        """Build NewsData.io query.
        Strategia: query ampia su corruzione italiana (ritorna molti articoli),
        poi filtro per PA nel post-processing. Una query troppo specifica tipo
        '"Comune di Bari" corruzione' → 0 risultati sul free tier.
        """
        # Query ampia — max 100 chars, free tier
        return "corruzione OR appalti OR inchiesta OR tangenti OR peculato"

    def _is_pa_relevant(self, article: dict, pa_name: str) -> bool:
        """Controlla se l'articolo menziona la PA specifica."""
        # Parole significative del nome PA (no articoli/preposizioni)
        SKIP = {
            "della", "delle", "degli", "dello", "del", "dei",
            "di", "da", "in", "con", "per", "su", "tra", "fra",
        }
        pa_words = [w.lower() for w in pa_name.split() if len(w) > 3 and w.lower() not in SKIP]
        text = " ".join([
            (article.get("title") or ""),
            (article.get("description") or ""),
            (article.get("text") or ""),
        ]).lower()
        # Almeno 1 parola chiave del nome PA presente nel testo
        return any(w in text for w in pa_words)

    @staticmethod
    def _days_to_date_range(days: int):
        """Return (from_date, to_date) strings in YYYY-MM-DD format."""
        to_date = datetime.utcnow()
        from_date = to_date - timedelta(days=days)
        return from_date.strftime("%Y-%m-%d"), to_date.strftime("%Y-%m-%d")

    @staticmethod
    def _normalize_article(raw: dict) -> dict:
        """Convert a NewsData.io result object to the common internal format
        (compatible with what GDELT returns after field mapping)."""
        # NewsData.io pubDate format: "2026-02-27 14:32:00" or ISO
        pub_date = raw.get("pubDate", "")
        try:
            dt = datetime.strptime(pub_date, "%Y-%m-%d %H:%M:%S")
            iso_date = dt.isoformat()
        except Exception:
            iso_date = datetime.utcnow().isoformat()

        # Built-in sentiment — available only on paid plans; handle gracefully
        nd_sentiment = raw.get("sentiment") or "neutral"
        if not isinstance(nd_sentiment, str) or "ONLY AVAILABLE" in nd_sentiment:
            nd_sentiment = "neutral"
        tone_map = {"positive": 20.0, "negative": -20.0, "neutral": 0.0}
        tone = tone_map.get(nd_sentiment.lower(), 0.0)

        # sentiment_stats may contain { "positive": 0.6, "neutral": 0.3, "negative": 0.1 }
        stats = raw.get("sentiment_stats") or {}
        if isinstance(stats, dict) and stats and not any("ONLY" in str(v) for v in stats.values()):
            tone = (
                stats.get("positive", 0) * 100
                - stats.get("negative", 0) * 100
            )

        keywords_raw = raw.get("keywords") or []
        if isinstance(keywords_raw, str):
            keywords_raw = [k.strip() for k in keywords_raw.split(",") if k.strip()]

        return {
            # Common fields used by routes/news.py
            "_source": "newsdata",
            "url": raw.get("link", ""),
            "title": raw.get("title", ""),
            "date": iso_date,
            "seendate": pub_date,          # keep raw for compatibility
            "source_domain": raw.get("source_id", ""),
            "domain": raw.get("source_url", raw.get("source_id", "")),
            "source_country": ", ".join(raw.get("country") or []),
            "sourcecountry": ", ".join(raw.get("country") or []),
            "language": (raw.get("language") or "Italian").title(),
            "tone": round(tone, 2),
            "themes": raw.get("category") or [],
            "keywords": keywords_raw,
            "description": raw.get("description", ""),
        }

    # ------------------------------------------------------------------
    # Public methods
    # ------------------------------------------------------------------

    async def search_articles(
        self,
        pa_name: str,
        timespan: str = "90d",
        max_records: int = 25,
    ) -> Dict:
        """Search articles from NewsData.io for the given PA.

        Args:
            pa_name: Normalized PA name (from GDELTClient.normalize_pa_name)
            timespan: e.g. "90d", "30d"
            max_records: max articles to return (free tier paginates at 10)

        Returns:
            {"success": bool, "articles": [...], "source": "newsdata"}
        """
        if not self.enabled:
            logger.info("NewsData.io disabled (no API key configured)")
            return {"success": False, "error": "no_api_key", "articles": [], "source": "newsdata"}

        query = self._build_query(pa_name)

        # NOTE: /1/latest does not support from_date/to_date (paid /1/archive only)
        # NOTE: adding 'category' together with country+language filters to zero on free tier
        params = {
            "apikey": self.api_key,
            "q": query,
            "country": "it",
            "language": "it",
        }

        logger.info(f"NewsData.io query for '{pa_name}': {query!r}")

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(self.base_url, params=params)

                if response.status_code == 401:
                    logger.error("NewsData.io: invalid API key (401)")
                    return {"success": False, "error": "invalid_api_key", "articles": [], "source": "newsdata"}
                if response.status_code == 422:
                    logger.warning(f"NewsData.io: query rejected (422): {response.text[:200]}")
                    return {"success": False, "error": "query_rejected", "articles": [], "source": "newsdata"}
                if response.status_code == 429:
                    logger.warning("NewsData.io: rate limit / daily quota exceeded (429)")
                    return {"success": False, "error": "rate_limit", "articles": [], "source": "newsdata"}

                response.raise_for_status()

                try:
                    data = response.json()
                except Exception:
                    logger.warning(f"NewsData.io non-JSON response: {response.text[:120]}")
                    return {"success": False, "error": "parse_error", "articles": [], "source": "newsdata"}

                if data.get("status") != "success":
                    msg = data.get("results", {})
                    logger.warning(f"NewsData.io error response: {msg}")
                    return {"success": False, "error": str(msg), "articles": [], "source": "newsdata"}

                raw_articles = data.get("results") or []
                normalized = [self._normalize_article(a) for a in raw_articles]
                # Prima filtra per rilevanza generale (corruzione/appalti)
                relevant = [a for a in normalized if self._is_relevant(a)]
                # Poi filtra per menzione della PA specifica
                pa_relevant = [a for a in relevant if self._is_pa_relevant(a, pa_name)]
                # Se nessun articolo menziona la PA, restituisci tutti quelli rilevanti
                # (utile per PA poco note — almeno il contesto nazionale è significativo)
                final = pa_relevant if pa_relevant else relevant
                logger.info(
                    f"NewsData.io: {len(normalized)} tot → {len(relevant)} per corruzione → "
                    f"{len(pa_relevant)} per PA '{pa_name}' → restituiti {len(final[:max_records])}"
                )
                return {"success": True, "articles": final[:max_records], "source": "newsdata"}

        except httpx.TimeoutException:
            logger.error(f"NewsData.io timeout for PA: {pa_name}")
            return {"success": False, "error": "timeout", "articles": [], "source": "newsdata"}
        except Exception as e:
            logger.error(f"NewsData.io unexpected error for '{pa_name}': {e}")
            return {"success": False, "error": str(e), "articles": [], "source": "newsdata"}

    async def search_articles_general_italy(self, max_records: int = 15) -> Dict:
        """Fallback: fetch latest Italian corruption/PA news without PA name filter."""
        if not self.enabled:
            return {"success": False, "error": "no_api_key", "articles": [], "source": "newsdata"}

        params = {
            "apikey": self.api_key,
            "q": "corruzione OR tangenti OR appalti OR contratti pubblici OR inchiesta OR peculato OR concussione",
            "country": "it",
            "language": "it",
        }

        logger.info("NewsData.io fallback: general Italy corruption news")
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                data = response.json()
                if data.get("status") != "success":
                    return {"success": False, "error": "api_error", "articles": [], "source": "newsdata"}
                raw_articles = data.get("results") or []
                normalized = [self._normalize_article(a) for a in raw_articles]
                relevant = [a for a in normalized if self._is_relevant(a)]
                logger.info(f"NewsData.io fallback: {len(normalized)} tot, {len(relevant)} rilevanti")
                return {"success": True, "articles": relevant[:max_records], "source": "newsdata"}
        except Exception as e:
            logger.error(f"NewsData.io fallback error: {e}")
            return {"success": False, "error": str(e), "articles": [], "source": "newsdata"}
