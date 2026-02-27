"""File metadata extractor — multi-format parser."""
import io
import logging
import tempfile
from typing import Optional

import httpx

from .parsers.pdf_parser import parse_pdf
from .parsers.docx_parser import parse_docx
from .parsers.xlsx_parser import parse_xlsx
from .parsers.pptx_parser import parse_pptx
from .parsers.csv_parser import parse_csv

logger = logging.getLogger(__name__)

PARSER_MAP = {
    "application/pdf": parse_pdf,
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": parse_docx,
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": parse_xlsx,
    "application/vnd.openxmlformats-officedocument.presentationml.presentation": parse_pptx,
    "text/csv": parse_csv,
}


class FileExtractor:
    """Estrae metadati interni dai file scaricandoli e parsandoli."""

    def __init__(self):
        self._http = httpx.AsyncClient(
            timeout=60,
            follow_redirects=True,
            verify=False,
            headers={"User-Agent": "PT-Transparency-Platform/1.0"},
        )

    async def extract(self, url: str, mimetype: Optional[str] = None) -> Optional[dict]:
        """
        Scarica il file ed estrae metadati interni.

        Args:
            url: URL del file (archive_url o original)
            mimetype: MIME type del file

        Returns:
            Dict con metadati specifici per formato
        """
        if not mimetype:
            return None

        parser = PARSER_MAP.get(mimetype)
        if not parser:
            return {"error": f"Unsupported mimetype: {mimetype}"}

        try:
            logger.info(f"Downloading {url} for file extraction")
            resp = await self._http.get(url)
            if resp.status_code != 200:
                return {"error": f"Download failed: {resp.status_code}"}

            content = resp.content
            result = parser(content)
            return result

        except Exception as e:
            logger.error(f"File extraction failed for {url}: {e}")
            return {"error": str(e)}

    def supported_types(self) -> list[dict]:
        return [
            {"mimetype": mime, "description": func.__doc__ or ""}
            for mime, func in PARSER_MAP.items()
        ]
