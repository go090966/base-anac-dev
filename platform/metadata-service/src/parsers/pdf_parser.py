"""PDF metadata parser using pypdf."""
import io
from typing import Optional


def parse_pdf(content: bytes) -> dict:
    """Estrai metadati da file PDF."""
    from pypdf import PdfReader

    try:
        reader = PdfReader(io.BytesIO(content))
        info = reader.metadata or {}

        result = {
            "pages": len(reader.pages),
            "title": _clean(info.get("/Title")),
            "author": _clean(info.get("/Author")),
            "subject": _clean(info.get("/Subject")),
            "creator": _clean(info.get("/Creator")),
            "producer": _clean(info.get("/Producer")),
            "creation_date": _clean(str(info.get("/CreationDate", ""))),
            "modification_date": _clean(str(info.get("/ModDate", ""))),
        }

        # Conta parole approssimative (dalle prime 5 pagine)
        word_count = 0
        for i, page in enumerate(reader.pages):
            if i >= 5:
                break
            text = page.extract_text() or ""
            word_count += len(text.split())

        if len(reader.pages) > 5:
            word_count = int(word_count * len(reader.pages) / 5)

        result["words"] = word_count

        # Keywords
        keywords = info.get("/Keywords", "")
        if keywords:
            result["keywords"] = [k.strip() for k in str(keywords).split(",") if k.strip()]

        return result

    except Exception as e:
        return {"error": f"PDF parse error: {str(e)}"}


def _clean(value: Optional[str]) -> Optional[str]:
    if not value or value == "None" or value == "":
        return None
    return str(value).strip()
