"""XLSX metadata parser using openpyxl."""
import io


def parse_xlsx(content: bytes) -> dict:
    """Estrai metadati da file XLSX."""
    from openpyxl import load_workbook

    try:
        wb = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        props = wb.properties

        sheets_info = []
        total_rows = 0
        for name in wb.sheetnames:
            ws = wb[name]
            rows = ws.max_row or 0
            cols = ws.max_column or 0
            sheets_info.append({"name": name, "rows": rows, "columns": cols})
            total_rows += rows

        result = {
            "title": props.title or None,
            "author": props.creator or None,
            "creation_date": str(props.created) if props.created else None,
            "modification_date": str(props.modified) if props.modified else None,
            "last_modified_by": props.lastModifiedBy or None,
            "sheets": [s["name"] for s in sheets_info],
            "sheets_count": len(wb.sheetnames),
            "sheets_detail": sheets_info,
            "total_rows": total_rows,
        }

        wb.close()
        return result

    except Exception as e:
        return {"error": f"XLSX parse error: {str(e)}"}
