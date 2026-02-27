import re
from typing import Any
from urllib.parse import urlparse


def schema_keys_from_branch_hint(text: str) -> list[str]:
    t = (text or "").lower()
    if not t:
        return []
    out: list[str] = []
    if re.search(r"\bart\.?\s*13\b", t) or re.search(r"art13(?=[^0-9a-z]|$)", t):
        out.append("art13")
    if re.search(r"\bart\.?\s*31\b", t) or re.search(r"art31(?=[^0-9a-z]|$)", t):
        out.append("art31")
    if re.search(r"\bart\.?\s*4\s*[- ]?\s*bis\b", t) or re.search(r"art4\s*bis(?=[^0-9a-z]|$)", t) or re.search(r"art4-bis(?=[^0-9a-z]|$)", t) or re.search(r"art4bis(?=[^0-9a-z]|$)", t):
        out.append("art4-bis")
    return out


def detect_ext(url_or_name: str, title: str = "") -> str:
    u = (url_or_name or "").lower().strip()
    t = (title or "").lower()
    ext = ""
    if u.startswith("http://") or u.startswith("https://"):
        try:
            p = urlparse(u)
            path = (p.path or "").lower()
            segments = [s for s in path.split("/") if s]
            # handle URLs like /.../file.pdf/<uuid>
            for seg in reversed(segments):
                m = re.search(r"\.([a-z0-9]{1,8})$", seg)
                if m:
                    ext = m.group(1).lower()
                    break
        except Exception:
            ext = ""
    else:
        m = re.search(r"\.([a-z0-9]{1,8})$", u)
        ext = (m.group(1) if m else "").lower()
    if not ext:
        m2 = re.search(r"\.([a-z0-9]{1,8})\b", t)
        ext = (m2.group(1) if m2 else "").lower()
    return ext


def schema_keys(branch_hint: str, url: str, title: str) -> list[str]:
    keys = schema_keys_from_branch_hint(branch_hint)
    if keys:
        return keys
    combo = " ".join([branch_hint or "", url or "", title or ""]).lower()
    return schema_keys_from_branch_hint(combo)


def infer_schema_keys(*, branch_hint: str, url: str, title: str, text: str) -> list[str]:
    combo = " ".join([branch_hint or "", url or "", title or ""]).lower()
    keys = schema_keys_from_branch_hint(combo)
    if keys:
        return keys
    t = (text or "").lower()
    all_text = combo + " " + t
    art13_hints = [
        "organigramma",
        "organi di indirizzo",
        "articolazione degli uffici",
        "incarichi",
        "compensi",
        "posizione organizzativa",
    ]
    art31_hints = [
        "controlli e rilievi",
        "oiv",
        "organo indipendente di valutazione",
        "organismo di valutazione",
        "validazione",
        "performance",
        "corte dei conti",
        "organi di revisione",
        "organi di controllo",
        "rilievi",
        "relazione sul funzionamento",
    ]
    art4bis_hints = [
        "pagamenti",
        "sintesi pagamenti",
        "beneficiari",
        "beneficiario",
        "trimestre",
        "uscita corrente",
        "conto capitale",
        "trasparenza nell'utilizzo delle risorse",
        "risorse pubbliche",
        "uscita in conto capitale",
    ]
    found: list[str] = []
    if any(h in all_text for h in art13_hints):
        found.append("art13")
    if any(h in all_text for h in art31_hints):
        found.append("art31")
    if any(h in all_text for h in art4bis_hints):
        found.append("art4-bis")
    return found


def is_json_schema(obj: Any) -> bool:
    if not isinstance(obj, dict):
        return False
    s = obj.get("$schema")
    if not isinstance(s, str):
        return False
    return "json-schema.org" in s


def schema_key_from_filename(name: str) -> str:
    n = (name or "").strip().lower()
    if not n:
        return ""
    if n.endswith(".schema.json"):
        n = n[: -len(".schema.json")]
    elif n.endswith(".json"):
        n = n[: -len(".json")]
    m = re.match(r"^(art\d+(?:-bis)?)\b", n)
    if m:
        return m.group(1)
    return n.split("-", 1)[0] if "-" in n else n


def schema_keywords(schema: dict) -> set[str]:
    out: set[str] = set()
    title = schema.get("title")
    if isinstance(title, str):
        for w in re.findall(r"[a-zA-ZÀ-ÿ0-9]{3,}", title.lower()):
            out.add(w)

    def walk(obj: Any, depth: int) -> None:
        if depth > 4:
            return
        if isinstance(obj, dict):
            props = obj.get("properties")
            if isinstance(props, dict):
                for k, v in list(props.items())[:80]:
                    if isinstance(k, str) and len(k) >= 3:
                        out.add(k.lower())
                    walk(v, depth + 1)
            defs = obj.get("$defs") if isinstance(obj.get("$defs"), dict) else obj.get("definitions")
            if isinstance(defs, dict):
                for v in list(defs.values())[:40]:
                    walk(v, depth + 1)
        elif isinstance(obj, list):
            for v in obj[:40]:
                walk(v, depth + 1)

    walk(schema, 0)
    return out


def compat_score(*, schema_key: str, schema_title: str, branch_hint: str, url: str, title: str, text: str, keywords: set[str]) -> int:
    combo = " ".join([branch_hint or "", url or "", title or ""]).lower()
    score = 0
    sk = (schema_key or "").strip().lower()
    if sk:
        if sk in combo:
            score += 55
        else:
            m = re.match(r"^art(\d+)(?:-bis)?$", sk)
            if m:
                num = m.group(1)
                if re.search(rf"\bart\.?\s*{re.escape(num)}\b", combo):
                    score += 55
            if sk == "art4-bis" and re.search(r"\bart\.?\s*4\s*[- ]?\s*bis\b", combo):
                score += 55
    # Bonus: text-based inference matches the schema key
    if sk and text:
        inferred = infer_schema_keys(branch_hint="", url="", title="", text=text)
        if sk in inferred and score < 55:
            score += 30
    if text:
        t = text.lower()
        hits = 0
        for kw in list(keywords)[:300]:
            if kw and kw in t:
                hits += 1
        if hits > 0:
            score += 40 + min(50, hits * 8)
    if schema_title and schema_title.lower() in combo:
        score += 10
    return min(100, max(0, int(score)))
