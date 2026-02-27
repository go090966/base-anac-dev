"""IPA data store with O(1) lookup and optimized search."""

from __future__ import annotations

import csv
import json
import os
import unicodedata
from typing import Dict, List, Optional

from .models import Administration


DISCOVERED_CACHE_FILE = "ipa_discovered_urls.json"


class IPAStore:
    """In-memory store for IPA administrations with O(1) code lookup."""

    def __init__(self) -> None:
        self._by_code: Dict[str, Administration] = {}
        self._all: List[Administration] = []
        self._search_index: List[tuple[str, str]] = []  # (normalized_text, code)
        self.transparency_map: Dict[str, str] = {}

    @property
    def count(self) -> int:
        return len(self._all)

    # ----------------------------------------------------------------
    # Lookup
    # ----------------------------------------------------------------

    def find_by_code(self, code: str) -> Optional[Administration]:
        return self._by_code.get(code)

    def search(self, query: str = "", limit: int = 10) -> List[Administration]:
        if not query:
            return self._all[:limit]
        q = _normalize(query)
        results: List[Administration] = []
        for norm_text, code in self._search_index:
            if q in norm_text:
                adm = self._by_code.get(code)
                if adm:
                    results.append(adm)
                    if len(results) >= limit:
                        break
        return results

    def list_codes(self, limit: int = 200) -> List[dict]:
        return [{"id": a.code, "name": a.name} for a in self._all[:limit] if a.code]

    # ----------------------------------------------------------------
    # Loading
    # ----------------------------------------------------------------

    def load_from_cache(self) -> None:
        # Load discovered URLs from persistent JSON cache
        if os.path.exists(DISCOVERED_CACHE_FILE):
            try:
                with open(DISCOVERED_CACHE_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.transparency_map.update(data)
                    print(f"[ipa-store] Loaded {len(data)} discovered URLs from JSON cache")
            except Exception as e:
                print(f"[ipa-store] Error loading discovered cache: {e}")

        # Load legacy TSV cache (ipa_at_links_cache.txt) if present
        at_cache = "ipa_at_links_cache.txt"
        if os.path.exists(at_cache):
            try:
                with open(at_cache, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f, delimiter="\t")
                    count = 0
                    for row in reader:
                        cod = (row.get("cod_amm") or "").strip()
                        uri = (row.get("uri_srv") or "").strip()
                        if cod and uri:
                            self.transparency_map[cod] = uri
                            count += 1
                    if count:
                        print(f"[ipa-store] Loaded {count} transparency links from TSV cache")
            except Exception:
                pass

        cache_file = "ipa_data_cache.txt"
        if os.path.exists(cache_file):
            try:
                admins = _parse_cache_file(cache_file, self.transparency_map)
                self._set_data(admins)
                print(f"[ipa-store] Loaded {self.count} administrations from cache")
            except Exception as e:
                print(f"[ipa-store] Error loading cache: {e}")

        if not self._all:
            print("[ipa-store] Using fallback data")
            self._set_data(_fallback_data())

    def reload(self, admins: List[Administration]) -> None:
        self._set_data(admins)

    def _set_data(self, admins: List[Administration]) -> None:
        self._all = admins
        self._by_code = {a.code: a for a in admins}
        self._search_index = [
            (_normalize(f"{a.name} {a.city} {a.code}"), a.code) for a in admins
        ]


# ----------------------------------------------------------------
# Helpers
# ----------------------------------------------------------------

def _normalize(text: str) -> str:
    return unicodedata.normalize("NFD", text).encode("ascii", "ignore").decode("ascii").lower()

def _normalize_url(raw: str) -> str:
    u = (raw or "").strip()
    if not u:
        return ""
    if u.startswith("http://") or u.startswith("https://"):
        return u
    return "https://" + u.lstrip("/")


def _fallback_data() -> List[Administration]:
    return [
        Administration(
            code="anac",
            name="Autorità Nazionale Anticorruzione",
            type="Autorità Indipendenti",
            region="Lazio",
            city="Roma",
            address="Via Marco Minghetti, 10",
            pec="protocollo@pec.anticorruzione.it",
            website="https://www.anticorruzione.it",
            transparency_url="https://www.anticorruzione.it/amministrazione-trasparente",
        ),
        Administration(
            code="c_f205",
            name="Comune di Milano",
            type="Comuni",
            region="Lombardia",
            city="Milano",
            website="https://www.comune.milano.it",
        ),
        Administration(
            code="m_sal",
            name="Ministero della Salute",
            type="Ministeri",
            region="Lazio",
            city="Roma",
            website="https://www.salute.gov.it",
        ),
    ]


def _parse_cache_file(
    cache_file: str, transparency_map: Dict[str, str]
) -> List[Administration]:
    admins: List[Administration] = []
    with open(cache_file, "r", encoding="utf-8") as f:
        sample = f.read(2048)
        f.seek(0)
        sep = ";" if sample.count(";") > sample.count("\t") else "\t"
        reader = csv.DictReader(f, delimiter=sep)
        if reader.fieldnames:
            reader.fieldnames = [
                fn.lstrip("\ufeff") if fn else fn for fn in reader.fieldnames
            ]
        colmap: Dict[str, str] = {}
        for fn in reader.fieldnames or []:
            if fn:
                colmap[fn.strip().lower()] = fn

        def _get(row: dict, *names: str) -> str:
            for name in names:
                k = name.strip().lower()
                src = colmap.get(k)
                if not src:
                    continue
                v = row.get(src)
                if v is None:
                    continue
                s = str(v).strip()
                if not s or s.lower() == "null":
                    continue
                return s
            return ""

        def _pick_mails(row: dict) -> tuple[str, str]:
            mails: list[tuple[str, str]] = []
            for i in range(1, 6):
                addr = _get(row, f"mail{i}")
                typ = _get(row, f"tipo_mail{i}")
                if addr:
                    mails.append((addr, typ))

            def is_pec(addr: str, typ: str) -> bool:
                t = (typ or "").strip().lower()
                a = (addr or "").strip().lower()
                if "pec" in t:
                    return True
                if "@pec." in a or a.endswith(".pec") or "legalmail" in a or "postacert" in a:
                    return True
                return False

            pec = ""
            email = ""
            for addr, typ in mails:
                if not pec and is_pec(addr, typ):
                    pec = addr.strip()
                    continue
                if not email and not is_pec(addr, typ):
                    email = addr.strip()
            if not email and mails:
                email = mails[0][0].strip()
            if not pec and mails and is_pec(mails[0][0], mails[0][1]):
                pec = mails[0][0].strip()
            return (email.lower(), pec.lower())

        for row in reader:
            code = _get(row, "cod_amm")
            name = _get(row, "des_amm")
            if not code or not name:
                continue
            email, pec = _pick_mails(row)
            admins.append(
                Administration(
                    code=code,
                    name=name,
                    type=_get(row, "tipologia_istat") or _get(row, "tipologia_amm"),
                    region=_get(row, "regione"),
                    city=_get(row, "comune"),
                    cap=_get(row, "cap"),
                    province=_get(row, "provincia"),
                    address=_get(row, "indirizzo"),
                    email=email,
                    pec=pec,
                    website=_normalize_url(_get(row, "sito_istituzionale")),
                    transparency_url=transparency_map.get(code, ""),
                    cf=_get(row, "cf") or _get(row, "codice_fiscale") or "",
                )
            )
    return admins
