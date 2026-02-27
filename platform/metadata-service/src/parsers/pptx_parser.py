"""PPTX metadata parser using python-pptx."""
import io


def parse_pptx(content: bytes) -> dict:
    """Estrai metadati da file PPTX."""
    from pptx import Presentation

    try:
        prs = Presentation(io.BytesIO(content))
        props = prs.core_properties

        slides_count = len(prs.slides)
        word_count = 0
        for slide in prs.slides:
            for shape in slide.shapes:
                if shape.has_text_frame:
                    for paragraph in shape.text_frame.paragraphs:
                        word_count += len(paragraph.text.split())

        result = {
            "title": props.title or None,
            "author": props.author or None,
            "subject": props.subject or None,
            "keywords": props.keywords or None,
            "creation_date": str(props.created) if props.created else None,
            "modification_date": str(props.modified) if props.modified else None,
            "slides": slides_count,
            "words": word_count,
        }

        return result

    except Exception as e:
        return {"error": f"PPTX parse error: {str(e)}"}
