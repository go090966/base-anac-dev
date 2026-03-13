"""GDELT API client service"""
import httpx
import json
import asyncio
import time
import re
import unicodedata
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from loguru import logger
from app.config import GDELT_API_BASE, GDELT_TIMEOUT, NEWS_KEYWORDS, NEWS_KEYWORDS_EN, PA_REGIONS


def _strip_accents(text: str) -> str:
    """Rimuove diacritici/accenti per compatibilità GDELT (es. Autorità → Autorita)."""
    return ''.join(
        c for c in unicodedata.normalize('NFD', text)
        if unicodedata.category(c) != 'Mn'
    )

class GDELTClient:
    """Client for GDELT 2.0 DOC API"""
    
    def __init__(self):
        self.base_url = GDELT_API_BASE
        self.timeout = GDELT_TIMEOUT
        self.last_request_time = 0
        self.rate_limit_delay = 15  # 15s tra richieste — GDELT richiede min 5s; 15s per sicurezza
        self._lock = asyncio.Lock()  # Serializza richieste GDELT per evitare 429
    
    @staticmethod
    def normalize_pa_name(pa_name: str) -> str:
        """Shorten and clean PA names for GDELT queries.
        Removes legal forms, abbreviations and special chars.
        E.g.: 'Autorita\' Nazionale Anticorruzione - A.N.AC.' → 'Autorita Nazionale Anticorruzione'
        """
        if not pa_name:
            return ""
        # Remove content in parentheses
        name = re.sub(r'\(.*?\)', '', pa_name)
        # Remove dotted abbreviations like A.N.AC. or M.I.T. (letters+dots patterns)
        name = re.sub(r'\b(?:[A-Z]{1,4}\.){2,}', '', name)
        # Remove isolated all-caps tokens (like ANAC, MIT, SPA)
        name = re.sub(r'\b[A-Z]{2,6}\b', '', name)
        # Replace separators (-, –, |, /) with space
        name = re.sub(r'[-–|/]', ' ', name)
        # Remove non-letter chars except spaces and apostrophe
        name = re.sub(r"[^a-zA-ZàèéìòùÀÈÉÌÒÙ0-9 ']", ' ', name)
        # Collapse multiple spaces
        name = re.sub(r'\s+', ' ', name).strip()
        # Keep only words longer than 3 characters (avoid short prepositions)
        words = [w for w in name.split() if len(w) > 3]
        if len(words) > 4:
            name = ' '.join(words[:4])
        else:
            name = ' '.join(words)
        return name or pa_name  # fallback to original if result is empty

    def build_query(self, pa_name: str, keywords: List[str] = None) -> str:
        """Build GDELT query for PA + Italian corruption keywords.
        IMPORTANTE: rimuove accenti dal pa_name — GDELT non indicizza caratteri diacritici.
        """
        if keywords is None:
            keywords = [
                "corruzione", "appalti", "tangenti", "inchiesta",
                "contratti pubblici", "concussione", "peculato",
                "corruption", "procurement", "bribery"
            ]

        # Rimuove accenti per compatibilità GDELT (es. "Autorità" → "Autorita")
        pa_ascii = _strip_accents(pa_name)

        deduped = list(dict.fromkeys(keywords))
        valid_kws = [kw for kw in deduped if len(kw) >= 5][:8]
        keyword_part = " OR ".join(f'"{kw}"' for kw in valid_kws)
        query = f'{pa_ascii} Italy ({keyword_part})'
        return query
    
    def _get_region_for_pa(self, pa_name: str) -> str:
        """Map PA name to region"""
        pa_lower = pa_name.lower()
        # Try exact match first
        for region, provinces in PA_REGIONS.items():
            if pa_lower in provinces:
                return region.replace("_", " ").title()
        # Fallback
        return "Italia"
    
    async def _rate_limit(self):
        """Enforce GDELT API rate limit (1 request per 5+ seconds).
        Uses asyncio.Lock so concurrent requests are serialized."""
        async with self._lock:
            elapsed = time.time() - self.last_request_time
            if elapsed < self.rate_limit_delay:
                wait_time = self.rate_limit_delay - elapsed
                logger.debug(f"Rate limiting: waiting {wait_time:.1f}s before GDELT request")
                await asyncio.sleep(wait_time)
            self.last_request_time = time.time()
    
    async def search_articles(
        self,
        pa_name: str,
        timespan: str = "90d",
        max_records: int = 150,
        keywords: List[str] = None
    ) -> Dict:
        """Search for articles mentioning PA + corruption keywords"""
        
        query = self.build_query(pa_name, keywords)
        
        params = {
            "query": query,
            "mode": "artlist",
            "format": "json",
            "timespan": timespan,
            "maxrecords": max_records,
            "sort": "datedesc"
        }
        
        logger.info(f"GDELT query for {pa_name}: {query}")

        # Retry su 429 con backoff
        for attempt in range(3):
            await self._rate_limit()
            try:
                async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
                    response = await client.get(self.base_url, params=params)

                    if response.status_code == 429:
                        wait = 20 * (attempt + 1)
                        logger.warning(f"GDELT 429 (tentativo {attempt+1}/3), attendo {wait}s")
                        await asyncio.sleep(wait)
                        continue

                    response.raise_for_status()

                    try:
                        data = response.json()
                    except Exception:
                        logger.warning(f"GDELT risposta non-JSON: {response.text[:120]}")
                        return {"success": False, "error": "parse_error", "articles": []}

                    articles = data.get("articles", [])
                    logger.info(f"GDELT: trovati {len(articles)} articoli per {pa_name}")
                    return {"success": True, "articles": articles, "query": query}

            except httpx.TimeoutException:
                logger.error(f"GDELT timeout per PA: {pa_name}")
                return {"success": False, "error": "timeout", "articles": []}
            except httpx.HTTPError as e:
                logger.error(f"GDELT HTTP error per {pa_name}: {e}")
                return {"success": False, "error": str(e), "articles": []}
            except Exception as e:
                logger.error(f"GDELT errore inatteso per {pa_name}: {e}")
                return {"success": False, "error": str(e), "articles": []}

        logger.error(f"GDELT: tutti i tentativi falliti per {pa_name}")
        return {"success": False, "error": "max_retries", "articles": []}
    
    async def search_with_sentiment(
        self,
        pa_name: str,
        timespan: str = "90d",
        max_records: int = 150
    ) -> Dict:
        """Search articles and get sentiment info"""
        
        query = self.build_query(pa_name)
        
        params = {
            "query": query,
            "mode": "tonechart",  # Get tone distribution
            "format": "json",
            "timespan": timespan,
            "maxrecords": max_records
        }
        
        await self._rate_limit()
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                
                try:
                    data = response.json()
                except Exception:
                    logger.warning(f"GDELT non-JSON sentiment response: {response.text[:120]}")
                    return {"success": False, "error": "rate_limit_text", "sentiment": {}}
                return {
                    "success": True,
                    "sentiment": data,
                    "query": query
                }
        
        except Exception as e:
            logger.error(f"GDELT sentiment error for {pa_name}: {str(e)}")
            return {"success": False, "error": str(e), "sentiment": {}}
    
    async def search_timeline(
        self,
        pa_name: str,
        timespan: str = "90d"
    ) -> Dict:
        """Get coverage timeline"""
        
        query = self.build_query(pa_name)
        
        params = {
            "query": query,
            "mode": "timelinevol",
            "format": "json",
            "timespan": timespan,
            "timelinesmooth": 5
        }
        
        await self._rate_limit()
        
        try:
            async with httpx.AsyncClient(timeout=self.timeout, verify=False) as client:
                response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                
                logger.debug(f"GDELT response status: {response.status_code}, len: {len(response.content)}")
                
                try:
                    data = response.json()
                except Exception:
                    logger.warning(f"GDELT non-JSON timeline response (rate limit?): {response.text[:120]}")
                    return {"success": False, "error": "rate_limit_text", "timeline": []}
                
                return {
                    "success": True,
                    "timeline": data.get("timeline", []),
                    "query": query
                }
        
        except Exception as e:
            logger.error(f"GDELT timeline error for {pa_name}: {str(e)}")
            return {"success": False, "error": str(e), "timeline": []}
