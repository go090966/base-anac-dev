"""DOCX metadata parser using python-docx."""
import io


def parse_docx(content: bytes) -> dict:
    """Estrai metadati da file DOCX."""
    from docx import Document

    try:
        doc = Document(io.BytesIO(content))
        props = doc.core_properties

        # Conta paragrafi e tabelle
        paragraphs = len(doc.paragraphs)
        tables = len(doc.tables)
        word_count = sum(len(p.text.split()) for p in doc.paragraphs)

        result = {
            "title": props.title or None,
            "author": props.author or None,
            "subject": props.subject or None,
            "keywords": props.keywords or None,
            "creation_date": str(props.created) if props.created else None,
            "modification_date": str(props.modified) if props.modified else None,
            "last_modified_by": props.last_modified_by or None,
            "paragraphs": paragraphs,
            "tables_count": tables,
            "words": word_count,
            "sections": len(doc.sections),
        }

        return result

    except Exception as e:
        return {"error": f"DOCX parse error: {str(e)}"}
