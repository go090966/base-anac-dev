"""CSV metadata parser."""
import io
import csv


def parse_csv(content: bytes) -> dict:
    """Estrai metadati da file CSV."""
    try:
        text = content.decode("utf-8", errors="replace")
        reader = csv.reader(io.StringIO(text))

        rows = list(reader)
        if not rows:
            return {"rows": 0, "columns": 0}

        headers = rows[0] if rows else []
        # Detect delimiter
        sniffer = csv.Sniffer()
        try:
            dialect = sniffer.sniff(text[:4096])
            delimiter = dialect.delimiter
        except csv.Error:
            delimiter = ","

        return {
            "rows": len(rows) - 1,  # escludi header
            "columns": len(headers),
            "headers": headers[:50],  # max 50 colonne
            "delimiter": delimiter,
            "has_header": sniffer.has_header(text[:4096]) if text else False,
        }

    except Exception as e:
        return {"error": f"CSV parse error: {str(e)}"}
