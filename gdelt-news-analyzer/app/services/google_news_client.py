"""Google News client — combina la libreria PyPI `GoogleNews` (primaria)
e il feed RSS pubblico (fallback).

Strategia:
  1. `GoogleNews` (PyPI) con query multiple mirate a corruzione/appalti
  2. RSS di Google News come fallback se la libreria non restituisce risultati

Tutti gli articoli sono taggati con `news_source: 'google_news'`.
"""
import asyncio
import time
import httpx
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List, Optional
from email.utils import parsedate_to_datetime
from loguru import logger
import re

try:
    from GoogleNews import GoogleNews as _GN
    _GOOGLENEWS_AVAILABLE = True
except ImportError:
    _GOOGLENEWS_AVAILABLE = False
    logger.warning("Libreria GoogleNews non disponibile — uso solo RSS fallback")


GOOGLE_NEWS_RSS = "https://news.google.com/rss/search"

# Parole generiche da escludere nella costruzione del nome-chiave PA
_SKIP_WORDS = {
    "nazionale", "autorità", "autorita", "ministero", "regione",
    "comune", "agenzia", "istituto", "ente", "pubblica",
    "amministrazione", "della", "delle", "degli", "dello",
    "italiane", "italiano", "italia", "servizio", "centro",
    "ufficio", "dipartimento", "azienda", "sanitaria",
}


def _normalize_date(value) -> str:
    """Converte vari formati data in ISO 8601 string."""
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, str) and value:
        # Prova RFC 2822 (RSS) prima
        try:
            return parsedate_to_datetime(value).isoformat()
        except Exception:
            pass
        # Prova formati ISO
        for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
            try:
                return datetime.strptime(value, fmt).isoformat()
            except ValueError:
                continue
        # Fallback: restituisce la stringa così com'è
        return value
    return None


def _extract_pa_keywords(pa_name: str) -> List[str]:
    """Estrae 1-2 parole chiave rappresentative dal nome della PA."""
    words = [
        w for w in pa_name.split()
        if len(w) > 4 and w.lower() not in _SKIP_WORDS
    ][:2]
    return words if words else [pa_name]


def clean_pa_name_for_search(pa_name: str) -> str:
    """
    Pulizia del nome PA per le query Google News / RSS.
    - Rimuove notazioni puntate (A.N.AC. → ANAC, M.I.T. → MIT)
    - Rimuove contenuto tra parentesi
    - Normalizza separatori e spazi
    - Se il nome contiene una sigla (2-6 lettere maiuscole) separa da parole lunghe,
      restituisce solo la sigla (es. "Autorita Nazionale Anticorruzione ANAC" → "ANAC")
    """
    name = pa_name.strip()
    # Rimuove parentesi e contenuto: "Comune di X (ente)" → "Comune di X"
    name = re.sub(r'\(.*?\)', '', name)
    # Converte notazioni puntate in sigla senza punti: A.N.AC. → ANAC
    name = re.sub(r'\b([A-Z])\.([A-Z])\.([A-Z]+)\.?', r'\1\2\3', name)
    name = re.sub(r'\b([A-Z])\.([A-Z])\.', r'\1\2', name)
    # Sostituisce separatori con spazio
    name = re.sub(r'[-–|/]', ' ', name)
    # Rimuove caratteri non alfanumerici tranne spazio e apostrofo
    name = re.sub(r"[^a-zA-Z\u00c0-\u017e0-9 ']", ' ', name)
    # Collassa spazi multipli
    name = re.sub(r'\s+', ' ', name).strip()
    if not name:
        return pa_name

    # Se il nome è già una sigla pura (2-8 lettere maiuscole), restituiscila direttamente
    if re.match(r'^[A-Z]{2,8}$', name):
        return name

    # Se il nome termina con una sigla (2-6 lettere tutte maiuscole), usa solo quella
    # Es: "Autorita Nazionale Anticorruzione ANAC" → "ANAC"
    m = re.search(r'(?<!\w)([A-Z]{2,6})$', name)
    if m:
        return m.group(1)

    # Se il nome inizia con una sigla seguita da descrizione lunga
    # Es: "ANAC Autorita Nazionale Anticorruzione" → "ANAC"
    m = re.match(r'^([A-Z]{2,6})\b', name)
    if m:
        # Applica solo se ci sono altre parole dopo la sigla (non una sigla isolata già gestita)
        rest = name[m.end():].strip()
        if rest:
            return m.group(1)

    return name


def _clean_url(url: str) -> str:
    """
    Rimuove i parametri di tracking Google (&ved=…&usg=…) che la libreria
    GoogleNews appende direttamente alla URL base senza '?', producendo
    URL non valide (es. https://example.com/article.html&ved=2ahUKE…).
    """
    if not url:
        return url
    # Taglia su &ved= o ?ved= (whichever comes first)
    for sep in ('&ved=', '?ved=', '&usg=', '?usg='):
        idx = url.find(sep)
        if idx != -1:
            url = url[:idx]
    return url.strip()


def _build_queries(pa_name: str) -> List[str]:
    """
    Genera 3 query con il nome esatto della PA tra virgolette.
    Il nome in virgolette forza Google a restituire SOLO articoli che
    citano esplicitamente quell'amministrazione.
    """
    quoted = f'"{pa_name}"'
    return [
        f'{quoted} corruzione appalti indagini',
        f'{quoted} reato irregolarità contratti pubblici',

    ]


def _fetch_via_googlenews_lib(
    pa_name: str,
    timespan: str = "90d",
    max_records: int = 30,
) -> List[dict]:
    """
    Usa la libreria PyPI `GoogleNews` (sincrona) per raccogliere articoli.
    Esegue query multiple e deduplica per link.
    Chiamare sempre in un thread executor (è bloccante).
    """
    if not _GOOGLENEWS_AVAILABLE:
        return []

    # Imposta il periodo: la libreria accetta stringhe come "1d","7d","30d".
    # Google limita la finestra reale a ~30 giorni via API pubblica, quindi
    # passiamo sempre il valore richiesto e lasciamo che sia Google a filtrare.
    days_str = timespan if timespan.endswith("d") else "90d"
    period = days_str

    queries = _build_queries(pa_name)
    seen: set = set()
    articles: List[dict] = []

    gn = _GN(lang="it", region="IT", period=period, encode="utf-8")

    for query in queries:
        try:
            gn.search(query)
            results = gn.results(sort=True)
            for r in results:
                link = (r.get("link") or "").strip()
                link = _clean_url(link)
                title = (r.get("title") or "").strip()
                if not title or link in seen:
                    continue
                seen.add(link)
                articles.append({
                    "_source": "google_news",
                    "news_source": "google_news",
                    "url": link,
                    "title": title,
                    "date": _normalize_date(r.get("datetime") or r.get("date") or ""),
                    "source_domain": (r.get("media") or "").strip(),
                    "source_country": "Italy",
                    "tone": 0.0,
                    "language": "Italian",
                    "themes": [],
                    "keywords": [],
                    "description": (r.get("desc") or "").strip(),
                })
            gn.clear()
            time.sleep(1.5)  # evita rate-limiting Google
        except Exception as e:
            logger.warning(f"GoogleNews lib query '{query}' error: {e}")
            gn.clear()

    return articles[:max_records]


class GoogleNewsClient:
    """Cerca notizie su Google News.

    Flusso:
      1. Tenta con la libreria PyPI `GoogleNews` (query multiple, it/IT)
      2. Se non restituisce risultati, cade sul feed RSS
    """

    def __init__(self):
        self.timeout = 20.0
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (compatible; NewsMonitor/1.0; "
                "+https://anticorruzione.it)"
            )
        }

    # ── RSS fallback ─────────────────────────────────────────────────

    def _build_rss_query(self, pa_name: str) -> str:
        kw = " ".join(_extract_pa_keywords(pa_name))
        return f"{kw} corruzione reato indagini"

    def _parse_rss(self, xml_text: str, max_records: int) -> List[dict]:
        articles = []
        try:
            root = ET.fromstring(xml_text)
            channel = root.find("channel")
            if channel is None:
                return []

            for item in channel.findall("item")[:max_records]:
                title = (item.findtext("title") or "").strip()
                url = _clean_url((item.findtext("link") or "").strip())
                pub_date_str = item.findtext("pubDate") or ""
                source_el = item.find("source")
                source_name = source_el.text.strip() if source_el is not None else ""

                try:
                    iso_date = parsedate_to_datetime(pub_date_str).isoformat()
                except Exception:
                    iso_date = datetime.utcnow().isoformat()

                if not title:
                    continue

                articles.append({
                    "_source": "google_news",
                    "news_source": "google_news",
                    "url": url,
                    "title": title,
                    "date": iso_date,
                    "source_domain": source_name,
                    "source_country": "Italy",
                    "tone": 0.0,
                    "language": "Italian",
                    "themes": [],
                    "keywords": [],
                    "description": "",
                })
        except ET.ParseError as e:
            logger.warning(f"Google News RSS parse error: {e}")
        return articles

    async def _search_rss(self, pa_name: str, max_records: int) -> List[dict]:
        query = self._build_rss_query(pa_name)
        params = {"q": query, "hl": "it", "gl": "IT", "ceid": "IT:it"}
        logger.info(f"Google News RSS fallback query: {query!r}")
        try:
            async with httpx.AsyncClient(
                timeout=self.timeout,
                headers=self.headers,
                follow_redirects=True,
            ) as client:
                response = await client.get(GOOGLE_NEWS_RSS, params=params)
                if response.status_code != 200:
                    logger.warning(f"Google News RSS HTTP {response.status_code}")
                    return []
                return self._parse_rss(response.text, max_records)
        except Exception as e:
            logger.error(f"Google News RSS errore per '{pa_name}': {e}")
            return []

    # ── Public API ───────────────────────────────────────────────────

    async def search_articles(
        self,
        pa_name: str,
        max_records: int = 15,
        timespan: str = "90d",
    ) -> Dict:
        """Cerca articoli su Google News (libreria PyPI → RSS fallback).

        Args:
            pa_name:     Nome dell'amministrazione pubblica
            max_records: Numero massimo di articoli da restituire
            timespan:    Periodo (es. '30d', '90d') — passato alla lib PyPI

        Returns:
            dict con chiavi 'success', 'articles', 'source'
        """
        # ── 1. Prova la libreria PyPI (in thread, è sincrona) ─────────
        if _GOOGLENEWS_AVAILABLE:
            try:
                loop = asyncio.get_event_loop()
                articles = await loop.run_in_executor(
                    None,
                    lambda: _fetch_via_googlenews_lib(pa_name, timespan, max_records),
                )
                if articles:
                    logger.info(
                        f"GoogleNews lib: {len(articles)} articoli per '{pa_name}' "
                        f"(tag: google_news)"
                    )
                    return {"success": True, "articles": articles, "source": "google_news"}
                logger.info(f"GoogleNews lib: 0 risultati per '{pa_name}', fallback RSS")
            except Exception as e:
                logger.warning(f"GoogleNews lib error per '{pa_name}': {e} — fallback RSS")

        # ── 2. Fallback RSS ───────────────────────────────────────────
        articles = await self._search_rss(pa_name, max_records)
        logger.info(f"Google News RSS: {len(articles)} articoli per '{pa_name}'")
        return {
            "success": len(articles) > 0,
            "articles": articles,
            "source": "google_news",
        }
