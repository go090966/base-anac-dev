"""
Monitoraggio RSS — metadati e snippet da feed, senza download full-text.

Pipeline:
  1. Legge N feed RSS italiani (feedparser)
  2. Filtra le entry per token del nome PA OPPURE keyword di corruzione/appalti
  3. Restituisce URL, titolo, summary, autore, data e keyword trovate

Logica di rilevanza (OR):
  - Il nome PA è riconoscibile nel titolo/summary (matching per token significativi)
  - Il titolo/summary contiene almeno 1 keyword corruzione/appalti
"""
import asyncio
import re
import time as _time
from datetime import datetime, timezone
from typing import Dict, List, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import quote_plus

import feedparser
from loguru import logger


def _google_news_rss_url(pa_name: str) -> str:
    """
    Genera un'URL Google News RSS con query specificatamente su PA + anticorruzione.
    Google News applica già il filtro di rilevanza, poi è sufficiente il filtro
    temporale in _scan_feed_sync (pa_name="" → skip filtro PA).
    """
    query = f'"{pa_name}" appalti OR corruzione OR inchiesta OR tangente OR gara'
    return f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=it&gl=IT&ceid=IT:it"


# ── Feed RSS italiani ────────────────────────────────────────────────────────
# Reddit è gestito separatamente via JSON API (_scan_reddit_sync)
RSS_FEEDS: Dict[str, str] = {
    # Fonti PA / anticorruzione / legalita specifiche
    "Agenda Digitale PA":    "https://www.agendadigitale.eu/feed/",
    "Forum PA":              "https://www.forumpa.it/feed/",
    "Diritto.it":            "https://www.diritto.it/feed/",
    "LeggiOggi":             "https://www.leggioggi.it/feed/",
    "Openpolis":             "https://www.openpolis.it/feed/",
    "Sole 24 Ore Norme":     "https://www.ilsole24ore.com/rss/norme-e-tributi.xml",
    "Sole 24 Ore PA":        "https://www.ilsole24ore.com/rss/economia.xml",
    # ANSA (3 sezioni funzionanti)
    "ANSA Cronaca":          "https://www.ansa.it/sito/notizie/cronaca/cronaca_rss.xml",
    "ANSA Politica":         "https://www.ansa.it/sito/notizie/politica/politica_rss.xml",
    "ANSA Economia":         "https://www.ansa.it/sito/notizie/economia/economia_rss.xml",
    # Fonti generaliste con buona copertura PA/cronaca giudiziaria
    "Il Fatto Quotidiano":   "https://www.ilfattoquotidiano.it/feed/",
    "Open Online":           "https://www.open.online/feed/",
    "Corriere della Sera":   "https://xml2.corriereobjects.it/rss/cronache.xml",
    "Corriere Politica":     "https://xml2.corriereobjects.it/rss/politica.xml",
    "La Repubblica":         "https://www.repubblica.it/rss/homepage/rss2.0.xml",
    "La Repubblica Politica":"https://www.repubblica.it/rss/politica/rss2.0.xml",
    "La Repubblica Cronaca": "https://www.repubblica.it/rss/cronaca/rss2.0.xml",
    "Il Giornale":           "https://www.ilgiornale.it/feed.rss",
    "Il Messaggero":         "https://www.ilmessaggero.it/rss/home.xml",
    "Libero Quotidiano":     "https://www.liberoquotidiano.it/rss.xml",
    "Il Riformista":         "https://www.ilriformista.it/feed/",
    "Linkiesta":             "https://www.linkiesta.it/feed/",
    "Panorama":              "https://www.panorama.it/feed/",
    "Inside Over":           "https://www.insideover.com/feed",
    "Il Sole 24 Ore":        "https://www.ilsole24ore.com/rss/italia.xml",
}

# ── Subreddit Reddit da interrogare via JSON API ─────────────────────────────
REDDIT_SOURCES: List[Dict] = [
    {"name": "Reddit r/italy — corruzione",   "subreddit": "italy",            "query": "corruzione appalti tangenti PA"},
    {"name": "Reddit r/politicaitaliana",     "subreddit": "politicaitaliana", "query": "corruzione appalti pubblica amministrazione"},
    {"name": "Reddit r/italy — appalti PA",   "subreddit": "italy",            "query": "appalti pubblica amministrazione"},
    {"name": "Reddit r/italiadollaro",        "subreddit": "italiadollaro",    "query": "corruzione appalti"},
]

# ── Keyword corruzione / appalti ─────────────────────────────────────────────
# Keyword FORTI: specifiche del dominio PA/anticorruzione.
# Se trovate nel testo (title+summary) bastano insieme al token PA per includere.
_STRONG_KEYWORDS: List[str] = [
    "corruzione",
    "appalto", "appalti", "gara d'appalto", "bando di gara",
    "anticorruzione",
    "tangente", "tangenti", "mazzetta", "bustarella",
    "misure cautelari",
    "interdittiva antimafia", "interdittiva prefettizia",
    "antimafia", "mafia", "camorra", "ndrangheta", "cosa nostra",
    "riciclaggio",
    "guardia di finanza",
    "whistleblowing", "segnalazione illecito",
    "peculato", "abuso d'ufficio", "abuso di ufficio",
    "concussione",
    "frode in appalto", "turbativa d'asta", "turbativa d'asta",
    "codice dei contratti", "codice appalti",
    "stazione appaltante", "ente appaltante", "collusione",
    "conflitto di interessi",
    "sequestro preventivo", "beni sequestrati",
    "traffico di influenze",
    "illecito", "illeciti", "irregolarità",
]

# Keyword DEBOLI: generiche — valide solo se il token PA è nel TITOLO.
# Evitano falsi positivi tipo "indagine presentata a Roma" in un summary di
# tutt'altro argomento.
_WEAK_KEYWORDS: List[str] = [
    "inchiesta", "indagine", "truffa", "frode",
    "arrestato", "arresti", "condannato", "processo",
    "pm", "procura", "gip", "magistratura",
    "sequestro",
]

# Unione per compatibilità (usata in _contains_keyword)
KEYWORDS: List[str] = _STRONG_KEYWORDS + _WEAK_KEYWORDS

# Stopword da ignorare nella tokenizzazione del nome PA
# NB: 'comune', 'provincia', 'regione' NON sono stopword — servono per il matching
# nel titolo (es. "Comune di Roma"), ma sono AMBIGUE nel testo libero italiano.
_PA_STOPWORDS = {
    'di', 'del', 'della', 'delle', 'dei', 'degli', 'il', 'la', 'lo', 'le',
    'gli', 'un', 'una', 'e', 'ed', 'o', 'in', 'per', 'con', 'su', 'da',
    'a', 'al', 'alla', 'alle', 'ai', 'agli', 'da', 'dal', 'dalla',
    'ente', 'azienda', 'asl', 'servizio', 'ufficio', 'istituto', 'istituzione',
    'servizi', 'pubblica', 'pubblico', 'locale', 'municipale',
}

# Token istituzionali generici: presenti in molti PA, ma AMBIGUI nel testo libero
# Es: "comune" → "esercito comune europeo", "regione" → "Regione siciliana" vs "nella regione"
_GENERIC_INSTITUTIONAL = {'comune', 'regione', 'provincia', 'citta', 'municipio',
                           'autorita', 'agenzia', 'ministero', 'dipartimento',
                           'prefettura', 'questura', 'procura'}

# ── Utility PA-name matching ──────────────────────────────────────────────────

def _pa_tokens(pa_name: str) -> List[str]:
    """
    Estrae i token significativi dal nome PA.
    Es: "Autorita Nazionale Anticorruzione ANAC" → ["autorita", "anticorruzione", "anac"]
    """
    tokens = []
    for word in pa_name.lower().split():
        w = re.sub(r"[^a-z0-9àèéìòùáíóú]", "", word)
        if len(w) >= 4 and w not in _PA_STOPWORDS:
            tokens.append(w)
    # Rimuovi duplicati mantenendo ordine
    seen: set = set()
    unique = []
    for t in tokens:
        if t not in seen:
            seen.add(t)
            unique.append(t)
    return unique or [pa_name.lower()[:20]]


def _pa_in_text(text: str, tokens: List[str], min_matches: int = 1) -> bool:
    """True se almeno `min_matches` token del nome PA compaiono nel testo."""
    tl = text.lower()
    return sum(1 for t in tokens if t in tl) >= min_matches


def _contains_strong_keyword(text: str) -> List[str]:
    """Restituisce le keyword FORTI trovate nel testo."""
    tl = text.lower()
    return [kw for kw in _STRONG_KEYWORDS if kw in tl]


def _pa_core_tokens(tokens: List[str]) -> List[str]:
    """
    Token 'core' del nome PA: rimuove le parole istituzionali generiche
    (comune, regione, provincia, ecc.) che sono ambigue nel testo libero italiano.
    Es: ["comune", "roma"] → ["roma"]
         ["anac"] → ["anac"]  (invariato: acronimo specifico)
    """
    core = [t for t in tokens if t not in _GENERIC_INSTITUTIONAL]
    return core if core else tokens  # fallback all tokens se tutto è generico


def _min_token_matches(tokens: List[str]) -> int:
    """
    Calcola quanti token del nome PA devono comparire nel testo per considerarlo rilevante.
    - 1 token (es. ANAC, INPS)     → basta 1
    - 2 token (es. Comune Roma)    → servono 2
    - 3+ token                     → bastano 2
    """
    n = len(tokens)
    if n <= 1:
        return 1
    return 2  # per 2+ token: almeno 2 devono comparire


# ── Utility keyword ───────────────────────────────────────────────────────────

def _contains_keyword(text: str) -> List[str]:
    """Restituisce le keyword trovate nel testo (case-insensitive)."""
    tl = text.lower()
    return [k for k in KEYWORDS if k in tl]


def _keyword_snippet(text: str, keyword: str, context: int = 140) -> str:
    idx = text.lower().find(keyword.lower())
    if idx == -1:
        return text[:context * 2]
    start = max(0, idx - context)
    end = min(len(text), idx + len(keyword) + context)
    snippet = text[start:end].strip()
    if start > 0:
        snippet = "…" + snippet
    if end < len(text):
        snippet = snippet + "…"
    return snippet


def _parse_date(entry) -> str:
    for attr in ("published_parsed", "updated_parsed"):
        val = getattr(entry, attr, None)
        if val:
            try:
                return datetime(*val[:6], tzinfo=timezone.utc).isoformat()
            except Exception:
                pass
    return datetime.now(timezone.utc).isoformat()


# ── Reddit JSON scraper ──────────────────────────────────────────────────────

def _scan_reddit_sync(
    feed_name: str,
    subreddit: str,
    query: str,
    pa_name: str,
    max_articles: int = 8,
    days_back: int = 30,
) -> List[Dict]:
    """
    Interroga il Reddit JSON search API per un subreddit con una query.
    Evita feedparser (bloccato da Reddit) usando requests con User-Agent corretto.
    """
    import requests as _req
    import time as _t

    results = []
    cutoff = _t.time() - days_back * 86400
    url = (
        f"https://www.reddit.com/r/{subreddit}/search.json"
        f"?q={quote_plus(query)}&restrict_sr=on&sort=new&t=month&limit=25"
    )
    headers = {
        "User-Agent": "MonitoraggioPA:1.0:anticorruzione (by /u/monitoraggio_pa)",
        "Accept":     "application/json",
    }
    try:
        resp = _req.get(url, headers=headers, timeout=15)
        if resp.status_code == 429:
            logger.warning(f"[{feed_name}] Reddit rate-limit (429)")
            return results
        if resp.status_code != 200:
            logger.warning(f"[{feed_name}] Reddit HTTP {resp.status_code}")
            return results
        data = resp.json()
        posts = data.get("data", {}).get("children", [])
        for post in posts:
            if len(results) >= max_articles:
                break
            p = post.get("data", {})
            title   = (p.get("title") or "").strip()
            summary = (p.get("selftext") or "").strip()[:300]
            link    = p.get("url") or f"https://www.reddit.com{p.get('permalink','')}"
            created = p.get("created_utc", 0)
            if not title or not link:
                continue
            if created and created < cutoff:
                continue
            art_date = datetime.fromtimestamp(created, tz=timezone.utc).isoformat() if created else datetime.now(timezone.utc).isoformat()
            rss_text = title + " " + summary
            kw_found = _contains_keyword(rss_text)
            snippet  = _keyword_snippet(rss_text, kw_found[0]) if kw_found else (summary or title)[:300]
            results.append({
                "url":            link,
                "title":          title,
                "author":         p.get("author", ""),
                "date":           art_date,
                "description":    summary or title[:300],
                "snippet":        snippet,
                "source_name":    feed_name,
                "tags":           ["reddit", subreddit],
                "keywords_found": kw_found[:6],
                "has_full_text":  False,
            })
    except Exception as e:
        logger.warning(f"[{feed_name}] Reddit JSON error: {e}")
    logger.info(f"[{feed_name}] → {len(results)} post Reddit trovati")
    return results


# ── Scansione feed RSS ────────────────────────────────────────────────────────

def _scan_feed_sync(
    feed_name: str,
    feed_url: str,
    pa_name: str,
    max_articles: int = 8,
    days_back: int = 7,
) -> List[Dict]:
    """
    Legge un feed RSS e restituisce metadati degli articoli rilevanti.
    Non scarica il contenuto delle pagine — usa solo ciò che è già nel feed.

    Criterio di inclusione (OR):
      - Il titolo/summary menziona token del nome PA, OPPURE
      - Il titolo/summary contiene almeno 1 keyword corruzione/appalti

    Eccezione: feed Reddit — già pre-filtrati dalla query di ricerca Reddit,
    il filtro locale viene saltato e si accettano tutte le entry.
    """
    # I feed Reddit sono già pre-filtrati dalla query di ricerca nell'URL:
    # passare il filtro locale genererebbe falsi negativi sui titoli Reddit
    # (spesso colloquiali), quindi li accettiamo tutti.
    results = []
    pa_tokens = _pa_tokens(pa_name)
    min_tok   = _min_token_matches(pa_tokens)
    cutoff    = datetime.now(timezone.utc).replace(
        hour=0, minute=0, second=0, microsecond=0
    ).timestamp() - days_back * 86400

    try:
        feed = feedparser.parse(feed_url)
    except Exception as e:
        logger.warning(f"feedparser error [{feed_name}]: {e}")
        return results

    if feed.bozo and not feed.entries:
        logger.warning(f"[{feed_name}] feed non valido/irraggiungibile: {getattr(feed, 'bozo_exception', 'N/A')}")
        return results

    entries = feed.entries or []
    logger.info(f"[{feed_name}] {len(entries)} entry | tokens PA: {pa_tokens[:4]} (min {min_tok}) | days_back={days_back}")

    for entry in entries[:200]:
        if len(results) >= max_articles:
            break

        title   = (entry.get("title") or "").strip()
        summary = (entry.get("summary") or entry.get("description") or "").strip()
        link    = (entry.get("link") or "").strip()
        if not link:
            continue
        # Alcuni feed (es. Corriere) pubblicano entry video con titolo vuoto:
        # usiamo la prima frase del summary come titolo effettivo.
        if not title and summary:
            dot_pos = summary.find('. ')
            title = summary[:dot_pos].strip() if 0 < dot_pos <= 150 else summary[:150].strip()
        if not title:
            continue

        # Filtro temporale
        entry_ts = None
        for attr in ("published_parsed", "updated_parsed"):
            val = getattr(entry, attr, None)
            if val:
                try:
                    entry_ts = datetime(*val[:6], tzinfo=timezone.utc).timestamp()
                    break
                except Exception:
                    pass
        if entry_ts is not None and entry_ts < cutoff:
            continue

        rss_text = title + " " + summary

        # ── Filtro rilevanza (3 livelli + L4 corruzione generica) ────────────
        # Nota: Reddit è gestito separatamente via _scan_reddit_sync.
        rss_text_low  = rss_text.lower()
        title_low     = title.lower()
        core_tokens   = _pa_core_tokens(pa_tokens)
        pa_name_lower = pa_name.lower()
        kw_found      = _contains_keyword(rss_text)
        kw_strong     = _contains_strong_keyword(rss_text)

        pa_exact          = pa_name_lower in rss_text_low
        pa_core_in_text   = _pa_in_text(rss_text_low, core_tokens, min_matches=1)
        pa_core_in_title  = _pa_in_text(title_low, core_tokens, min_matches=1)

        if pa_exact:
            pass   # L1: nome PA esatto nel testo
        elif pa_core_in_text and kw_strong:
            pass   # L2: core token nel testo + keyword forte
        elif pa_core_in_title and kw_found:
            pass   # L3: core token in titolo + qualsiasi keyword
        else:
            continue

        # Snippet dall'RSS stesso (nessun download aggiuntivo)
        if kw_found:
            snippet = _keyword_snippet(rss_text, kw_found[0])
        elif pa_tokens:
            snippet = _keyword_snippet(rss_text, pa_tokens[0])
        else:
            snippet = (summary or title)[:300]

        author   = (getattr(entry, "author", None) or "").strip()
        art_date = _parse_date(entry)

        # Tag/categorie dal feed
        tags: List[str] = []
        for tag_obj in getattr(entry, "tags", []):
            label = getattr(tag_obj, "term", None) or getattr(tag_obj, "label", None)
            if label:
                tags.append(label.strip())

        results.append({
            "url":             link,
            "title":           title,
            "author":          author,
            "date":            art_date,
            "description":     (summary[:300] if summary else title[:300]),
            "snippet":         snippet,
            "source_name":     feed_name,
            "tags":            tags[:5],
            "keywords_found":  kw_found[:6],
            "has_full_text":   False,
        })

    logger.info(f"[{feed_name}] → {len(results)} articoli rilevanti estratti")
    return results


# Import normalization from Google News client
from app.services.google_news_client import clean_pa_name_for_search

class TrafilaturaClient:
    """
    Scansiona più feed RSS italiani in parallelo ed estrae il testo
    completo degli articoli rilevanti per la PA selezionata.
    """

    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers

    def scan_feeds(
        self,
        pa_name: str,
        feeds: Optional[Dict[str, str]] = None,
        max_per_feed: int = 8,
        days_back: int = 7,
    ) -> Dict:
        """
        Scansiona i feed (default: RSS_FEEDS) in parallelo con ThreadPoolExecutor.
        
        Args:
            pa_name:      Nome PA da cercare nei testi
            feeds:        Dict {nome: url} — se None usa RSS_FEEDS
            max_per_feed: Numero massimo articoli per feed
            days_back:    Filtra articoli pubblicati negli ultimi N giorni

        Returns:
            {
              articles: [...],
              sources_scanned: int,
              entries_checked: int,
              extracted_count: int,
              scan_time_s: float,
              sources_detail: [{name, url, found}]
            }
        """
        feeds = feeds or RSS_FEEDS
        t0 = _time.time()
        all_articles: List[Dict] = []
        sources_detail: List[Dict] = []

        # ── Feed Google News dinamico ─────────────────────────────────────────
        gn_url  = _google_news_rss_url(pa_name)
        gn_name = f"Google News — {pa_name[:40]}"
        try:
            gn_arts = _scan_feed_sync(gn_name, gn_url, "", max_per_feed, days_back)
            all_articles.extend(gn_arts)
            sources_detail.append({"name": gn_name, "url": gn_url, "found": len(gn_arts)})
            logger.info(f"[Google News RSS] → {len(gn_arts)} articoli per '{pa_name}'")
        except Exception as e:
            logger.warning(f"[Google News RSS] errore: {e}")
            sources_detail.append({"name": gn_name, "url": gn_url, "found": 0, "error": str(e)})

        with ThreadPoolExecutor(max_workers=self.max_workers + 4) as pool:
            # Feed RSS standard
            rss_futures = {
                pool.submit(_scan_feed_sync, name, url, pa_name, max_per_feed, days_back): ("rss", name)
                for name, url in feeds.items()
            }
            # Reddit via JSON API (indipendente da RSS_FEEDS)
            reddit_futures = {
                pool.submit(
                    _scan_reddit_sync,
                    src["name"], src["subreddit"], src["query"],
                    pa_name, max_per_feed, days_back
                ): ("reddit", src["name"])
                for src in REDDIT_SOURCES
            }
            all_futures = {**rss_futures, **reddit_futures}

            for future in as_completed(all_futures):
                kind, name = all_futures[future]
                try:
                    arts = future.result()
                    all_articles.extend(arts)
                    url_ref = feeds.get(name, f"reddit://{name}") if kind == "rss" else f"reddit://{name}"
                    sources_detail.append({"name": name, "url": url_ref, "found": len(arts)})
                except Exception as e:
                    logger.error(f"Feed {name} error: {e}")
                    sources_detail.append({"name": name, "url": "", "found": 0, "error": str(e)})

        # Deduplica per URL
        seen: set = set()
        unique: List[Dict] = []
        for a in all_articles:
            if a["url"] not in seen:
                seen.add(a["url"])
                unique.append(a)

        # Ordina per data desc
        unique.sort(key=lambda x: x.get("date", ""), reverse=True)

        scan_time = round(_time.time() - t0, 1)
        total_sources = len(feeds) + len(REDDIT_SOURCES) + 1  # +1 Google News
        logger.info(
            f"RSS scan completato in {scan_time}s — "
            f"{total_sources} fonti, {len(unique)} articoli unici"
        )
        return {
            "articles": unique,
            "sources_scanned": total_sources,
            "extracted_count": sum(1 for a in unique if a.get("has_full_text")),
            "scan_time_s": scan_time,
            "sources_detail": sorted(sources_detail, key=lambda x: x["found"], reverse=True),
        }

    async def scan_feeds_async(
        self,
        pa_name: str,
        feeds: Optional[Dict[str, str]] = None,
        max_per_feed: int = 8,
        days_back: int = 7,
    ) -> Dict:
        """Wrapper asincrono per scan_feeds (eseguito in thread executor)."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: self.scan_feeds(pa_name, feeds, max_per_feed, days_back),
        )
