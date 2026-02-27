"""Discovery automatica dell'URL Amministrazione Trasparente."""
import logging
from typing import Optional
from urllib.parse import urljoin

import httpx

logger = logging.getLogger(__name__)

# Path comuni usati dalle PA italiane per AT
TRANSPARENCY_PATHS = [
    "/amministrazione-trasparente",
    "/amministrazione-trasparente/",
    "/it/amministrazione-trasparente",
    "/web/it/amministrazione-trasparente.page",
    "/trasparenza",
    "/trasparenza/",
    "/it/trasparenza",
    "/index.php/amministrazione-trasparente",
    "/amministrazione_trasparente",
    "/amm-trasparente",
]


class TransparencyFinder:
    """Scopre l'URL di Amministrazione Trasparente di un sito PA."""

    def __init__(self):
        self._http = httpx.AsyncClient(
            timeout=15,
            follow_redirects=True,
            verify=False,
        )

    async def close(self):
        await self._http.aclose()

    async def find(self, site_url: Optional[str]) -> Optional[str]:
        """
        Prova i path comuni per trovare la pagina AT.

        Returns:
            URL della pagina AT se trovata, None altrimenti.
        """
        if not site_url:
            return None

        base = site_url.rstrip("/")

        for path in TRANSPARENCY_PATHS:
            url = f"{base}{path}"
            try:
                resp = await self._http.head(url)
                if resp.status_code in (200, 301, 302):
                    final_url = str(resp.url) if resp.url else url
                    logger.info(f"Found transparency URL: {final_url}")
                    return final_url
            except (httpx.HTTPError, Exception):
                continue

        # Fallback: cerca link nel body della homepage
        try:
            resp = await self._http.get(base, timeout=20)
            if resp.status_code == 200:
                body_lower = resp.text.lower()
                for keyword in ["amministrazione trasparente", "amministrazione-trasparente"]:
                    idx = body_lower.find(keyword)
                    if idx != -1:
                        # Cerca href
                        start = body_lower.rfind('href="', max(0, idx - 300), idx)
                        if start != -1:
                            start += 6
                            end = body_lower.find('"', start)
                            if end != -1:
                                href = resp.text[start:end]
                                full_url = urljoin(base, href)
                                logger.info(f"Found transparency URL from link: {full_url}")
                                return full_url
        except Exception:
            pass

        return None
