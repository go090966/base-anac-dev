"""
Crawler di notizie: per ogni testata configurata, costruisce
l'URL di ricerca (es. https://www.ansa.it/ricerca/?query=...) e usa
Crawl4AI per estrarre i titoli/link degli articoli trovati.

Ogni testata ha una configurazione con:
  - search_url_template : URL con {query} da riempire
  - article_selector    : CSS selector (per BeautifulSoup) degli elementi articolo
  - title_sel           : CSS selector del titolo dentro article_selector
  - link_sel            : CSS selector del link dentro article_selector
  - date_sel            : CSS selector (opzionale) della data
"""
from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import quote_plus, urljoin

from bs4 import BeautifulSoup
from loguru import logger

from .crawl4ai_client import Crawl4AIClient


# ── Configurazione testate ────────────────────────────────────────────────────
# Ogni testata specifica come costruire la ricerca e come parsare i risultati.
# Formato URL: {query} viene sostituito con la query urlencoded.
NEWS_SOURCES: List[Dict[str, Any]] = [
    {
        "name": "ANSA Ricerca",
        "search_url": "https://www.ansa.it/ricerca/ansait/search.shtml?searchText={query}",
        "base_url": "https://www.ansa.it",
        "article_sel": "article.news-item, .news-list-item, li.result",
        "title_sel": "h3, h2, .title",
        "link_sel": "a[href]",
        "date_sel": "time, .date",
    },
    {
        "name": "Il Fatto Quotidiano",
        "search_url": "https://www.ilfattoquotidiano.it/?s={query}",
        "base_url": "https://www.ilfattoquotidiano.it",
        "article_sel": "article, .post",
        "title_sel": "h2, h3, .entry-title",
        "link_sel": "a[href]",
        "date_sel": "time, .date",
    },
    {
        "name": "Open Online",
        "search_url": "https://www.open.online/?s={query}",
        "base_url": "https://www.open.online",
        "article_sel": "article, .post-card",
        "title_sel": "h2, h3",
        "link_sel": "a[href]",
        "date_sel": "time",
    },
    {
        "name": "La Repubblica",
        "search_url": "https://ricerca.repubblica.it/repubblica/archivio/repubblica/key/{query}.html",
        "base_url": "https://www.repubblica.it",
        "article_sel": ".search-result, article, .article-item",
        "title_sel": "h2, h3, .headline",
        "link_sel": "a[href]",
        "date_sel": ".date, time",
    },
    {
        "name": "Corriere della Sera",
        "search_url": "https://www.corriere.it/ricerca/?q={query}",
        "base_url": "https://www.corriere.it",
        "article_sel": ".search-item, article, .result-item",
        "title_sel": "h2, h3, .title",
        "link_sel": "a[href]",
        "date_sel": "time, .date",
    },
    {
        "name": "Il Giornale",
        "search_url": "https://www.ilgiornale.it/?s={query}",
        "base_url": "https://www.ilgiornale.it",
        "article_sel": "article, .item",
        "title_sel": "h2, h3",
        "link_sel": "a[href]",
        "date_sel": "time, .date",
    },
    {
        "name": "Linkiesta",
        "search_url": "https://www.linkiesta.it/?s={query}",
        "base_url": "https://www.linkiesta.it",
        "article_sel": "article, .post",
        "title_sel": "h2, h3",
        "link_sel": "a[href]",
        "date_sel": "time",
    },
]


# ── Keyword anticorruzione (usate per costruire la query di ricerca) ──────────
PA_SEARCH_KEYWORDS = ["appalti", "corruzione", "anticorruzione", "tangente", "inchiesta", "truffa"]


def _build_query(pa_name: str) -> str:
    """Costruisce la query di ricerca: nome PA + prime keyword PA."""
    return f'"{pa_name}" appalti corruzione'


def _parse_articles_from_html(
    html: str,
    source_cfg: Dict[str, Any],
    max_articles: int = 10,
) -> List[Dict[str, Any]]:
    """
    Parsa l'HTML di una pagina di ricerca con BeautifulSoup ed estrae articoli.
    Usa i CSS selector configurati per la testata.
    """
    soup = BeautifulSoup(html, "lxml")
    articles = []
    base = source_cfg.get("base_url", "")

    # Cerca elementi articolo con il selector configurato
    candidates = soup.select(source_cfg["article_sel"])

    # Fallback: se non trovati col selector specifico, usa <article> generico
    if not candidates:
        candidates = soup.find_all("article")

    for el in candidates[:max_articles * 2]:
        # Titolo
        title_el = el.select_one(source_cfg["title_sel"])
        title = (title_el.get_text(strip=True) if title_el else "").strip()

        # Link
        link_el = el.select_one(source_cfg["link_sel"])
        link = ""
        if link_el:
            href = link_el.get("href", "")
            if href.startswith("http"):
                link = href
            elif href.startswith("/"):
                link = urljoin(base, href)

        # Data (opzionale)
        date_str = ""
        date_sel = source_cfg.get("date_sel", "")
        if date_sel:
            date_el = el.select_one(date_sel)
            if date_el:
                date_str = date_el.get("datetime", "") or date_el.get_text(strip=True)

        # Snippet: primo paragrafo o testo dell'elemento
        snippet_el = el.find("p")
        snippet = (snippet_el.get_text(strip=True) if snippet_el else el.get_text(strip=True)[:200])

        if title and link:
            articles.append({
                "title": title[:250],
                "url": link,
                "snippet": snippet[:400],
                "date": date_str[:50],
                "source_name": source_cfg["name"],
            })
            if len(articles) >= max_articles:
                break

    return articles


async def crawl_news_source(
    client: Crawl4AIClient,
    source_cfg: Dict[str, Any],
    pa_name: str,
    max_articles: int = 10,
) -> List[Dict[str, Any]]:
    """
    Crawla una singola testata: costruisce l'URL di ricerca, lo crawla con
    Crawl4AI e parsa gli articoli dall'HTML restituito.
    """
    query = _build_query(pa_name)
    search_url = source_cfg["search_url"].replace("{query}", quote_plus(query))

    logger.info(f"[{source_cfg['name']}] Crawling: {search_url[:80]}...")

    try:
        result = await client.crawl(search_url, word_count_threshold=20, timeout=25.0)
    except Exception as e:
        logger.warning(f"[{source_cfg['name']}] Errore crawl: {e}")
        return []

    if not result.get("success"):
        logger.warning(f"[{source_cfg['name']}] crawl4ai ha restituito success=False")
        return []

    html_content = result.get("html", "")
    if not html_content:
        logger.warning(f"[{source_cfg['name']}] HTML vuoto")
        return []

    articles = _parse_articles_from_html(html_content, source_cfg, max_articles)
    logger.info(f"[{source_cfg['name']}] → {len(articles)} articoli estratti")
    return articles
