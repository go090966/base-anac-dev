import asyncio
import csv
import os
import httpx
import json
import unicodedata
from datetime import datetime, timezone
from typing import List, Optional, Dict
from models import Administration

class IPAService:
    DISCOVERED_CACHE_FILE = "ipa_discovered_urls.json"

    def __init__(self):
        self.data: List[Administration] = []
        self.transparency_map: Dict[str, str] = {}
        self.ssl_verify = os.environ.get("IPA_SSL_VERIFY", "1").strip().lower() not in ("0", "false", "no", "off")
        self.ckan_api_url = "https://www.indicepa.gov.it/ipa-dati/api/3/action/package_show?id=amministrazioni"
        # NOTE: serv_amm.txt has been officially deprecated by AgID (dataset is empty).
        # Transparency URL discovery now relies on live probing + persistent cache.
        self.load_from_cache()

    def normalize_text(self, text: str) -> str:
        return unicodedata.normalize('NFD', text).encode('ascii', 'ignore').decode('ascii').lower()

    def load_from_cache(self):
        cache_file = "ipa_data_cache.txt"
        if os.path.exists(cache_file):
            try:
                self.data = self.parse_cache_file(cache_file)
                print(f"Loaded {len(self.data)} administrations from cache")
            except Exception as e:
                print(f"Error loading IPA cache: {e}")
                self.data = []
        
        # Fallback if empty (network issues or first run fail)
        if not self.data:
            print("Warning: IPA data empty. Loading fallback data for testing.")
            self.data = [
                Administration(code="cvtiap", name="Autorita' Nazionale Anticorruzione - A.N.AC.", type="Autorità Indipendenti", region="Lazio", city="Roma", address="Via Marco Minghetti, 10", email="protocollo@pec.anticorruzione.it", pec="protocollo@pec.anticorruzione.it", website="https://www.anticorruzione.it", transparency_url="https://www.anticorruzione.it/amministrazione-trasparente/", cf="", last_update=""),
                Administration(code="c_f205", name="Comune di Milano", type="Comuni", region="Lombardia", city="Milano", address="Piazza della Scala, 2", email="protocollo@postacert.comune.milano.it", pec="protocollo@postacert.comune.milano.it", website="https://www.comune.milano.it", transparency_url="https://www.comune.milano.it/amministrazione-trasparente", cf="", last_update=""),
                Administration(code="m_sal", name="Ministero della Salute", type="Ministeri", region="Lazio", city="Roma", address="Viale Giorgio Ribotta, 5", email="protocollo@pec.ministerosalute.it", pec="protocollo@pec.ministerosalute.it", website="https://www.salute.gov.it", transparency_url="https://www.salute.gov.it/amministrazione-trasparente/", cf="", last_update=""),
            ]

        # Load transparency map if cache exists
        at_cache = "ipa_at_links_cache.txt"
        if os.path.exists(at_cache):
            try:
                with open(at_cache, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f, delimiter='\t')
                    for row in reader:
                        self.transparency_map[row['cod_amm']] = row['uri_srv']
                print(f"Loaded {len(self.transparency_map)} transparency links from legacy cache")
            except Exception:
                pass

        # Load discovered URLs persistent cache (JSON)
        if os.path.exists(self.DISCOVERED_CACHE_FILE):
            try:
                with open(self.DISCOVERED_CACHE_FILE, 'r', encoding='utf-8') as f:
                    discovered = json.load(f)
                if isinstance(discovered, dict):
                    # Merge: discovered overrides legacy
                    self.transparency_map.update(discovered)
                    print(f"Loaded {len(discovered)} discovered transparency URLs from JSON cache")
            except Exception as e:
                print(f"Warning: could not load discovered URLs cache: {e}")

    def _save_discovered_cache(self):
        """Persist discovered transparency URLs to JSON file."""
        try:
            tmp = f"{self.DISCOVERED_CACHE_FILE}.tmp"
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump(self.transparency_map, f, ensure_ascii=False, indent=1)
            os.replace(tmp, self.DISCOVERED_CACHE_FILE)
        except Exception as e:
            print(f"Warning: could not save discovered URLs cache: {e}")

    def parse_cache_file(self, cache_file: str) -> List[Administration]:
        admins = []
        with open(cache_file, 'r', encoding='utf-8') as f:
            # Detect separator
            sample = f.read(2048)
            f.seek(0)
            sep = ';' if sample.count(';') > sample.count('\t') else '\t'

            reader = csv.DictReader(f, delimiter=sep)
            if reader.fieldnames:
                reader.fieldnames = [fn.lstrip('\ufeff') if fn else fn for fn in reader.fieldnames]
            colmap: Dict[str, str] = {}
            for fn in (reader.fieldnames or []):
                if not fn:
                    continue
                key = fn.strip().lower()
                if key and key not in colmap:
                    colmap[key] = fn

            def _get(row: dict, *names: str) -> str:
                for name in names:
                    if not name:
                        continue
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

            def _normalize_url(raw: str) -> str:
                u = (raw or "").strip()
                if not u:
                    return ""
                if u.startswith("http://") or u.startswith("https://"):
                    return u
                return "https://" + u.lstrip("/")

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
                    if a.endswith("@pec.istruzione.it") or a.endswith("@pec.interno.it"):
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
                code = _get(row, 'cod_amm')
                name = _get(row, 'des_amm')
                if not code or not name:
                    continue

                email, pec = _pick_mails(row)
                city = _get(row, 'comune')
                region = _get(row, 'regione')
                province = _get(row, 'provincia')
                cap = _get(row, 'cap')
                address = _get(row, 'indirizzo')

                admin = Administration(
                    code=code,
                    name=name,
                    type=_get(row, 'tipologia_istat') or _get(row, 'tipologia_amm'),
                    region=region,
                    city=city,
                    cap=cap,
                    province=province,
                    address=address,
                    email=email,
                    pec=pec,
                    website=_normalize_url(_get(row, 'sito_istituzionale')),
                    transparency_url=self.transparency_map.get(code, ''), 
                    cf=_get(row, 'cf') or _get(row, 'codice_fiscale') or '',
                    last_update=''  # Not available in dataset
                )
                admins.append(admin)
        return admins

    async def check_and_sync(self):
        print("Checking IPA OpenData...")
        try:
            # Sync main admin data
            remote_url, remote_time = await self.check_ckan(self.ckan_api_url)
            print(f"Main admin dataset: remote_url={remote_url}, remote_time={remote_time}")
            if remote_url:
                await self.sync_file(remote_url, "ipa_data_cache.txt", remote_time)

            # NOTE: serv_amm.txt (servizi-delle-amministrazioni) has been officially
            # deprecated by AgID — the dataset is empty (only header row).
            # Transparency URLs are now discovered via live probing and cached in
            # ipa_discovered_urls.json for persistence across restarts.

            if os.path.exists("ipa_data_cache.txt"):
                self.data = self.parse_cache_file("ipa_data_cache.txt")
                print(f"IPA sync complete. Total admins: {len(self.data)}")
            else:
                print("IPA sync failed: ipa_data_cache.txt was not created")
        except Exception as e:
            print(f"IPA sync failed: {e}")
            import traceback
            traceback.print_exc()

    async def sync_file(self, url: str, local_path: str, remote_time: datetime):
        use_remote = False
        if os.path.exists(local_path):
            local_time = datetime.fromtimestamp(os.path.getmtime(local_path), tz=timezone.utc)
            # Ensure remote_time is offset-aware
            if remote_time.tzinfo is None:
                remote_time = remote_time.replace(tzinfo=timezone.utc)
            
            if local_time < remote_time:
                use_remote = True
        else:
            use_remote = True

        if use_remote:
            print(f"Downloading {url} to {local_path}...")
            await self.download_to_cache(url, local_path)

    async def check_ckan(self, api_url: str) -> tuple[Optional[str], datetime]:
        async with httpx.AsyncClient(timeout=15.0, verify=self.ssl_verify) as client:
            try:
                resp = await client.get(api_url)
                resp.raise_for_status()
                data = resp.json()
                if not data.get('success'): return None, datetime.now(timezone.utc)
                result = data['result']
                mod_time = datetime.fromisoformat(result['metadata_modified'].replace('Z', '+00:00'))
                download_url = next((res['url'] for res in result.get('resources', []) if res.get('format', '').upper() in ['TXT', 'CSV']), None)
                return download_url, mod_time
            except Exception as e:
                print(f"Error checking CKAN {api_url}: {e}")
                return None, datetime.now(timezone.utc)

    async def download_to_cache(self, url: str, path: str):
        async with httpx.AsyncClient(timeout=120.0, verify=self.ssl_verify) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            ct = (resp.headers.get("content-type") or "").lower()
            if "text/html" in ct or resp.content[:20].lstrip().startswith(b"<!doctype") or resp.content[:20].lstrip().startswith(b"<html"):
                raise RuntimeError(f"Unexpected content-type for IPA dataset: {ct or 'unknown'}")

            tmp = f"{path}.tmp"
            with open(tmp, 'wb') as f:
                f.write(resp.content)
            os.replace(tmp, path)

    async def process_at_links(self):
        print("Processing transparency links...")
        at_links: Dict[str, str] = {}
        raw_file = "ipa_at_links_raw.txt"
        if not os.path.exists(raw_file): return

        def score(u: str, name: str, desc: str) -> int:
            url_l = (u or "").lower()
            n = (name or "").lower()
            d = (desc or "").lower()
            s = 0
            if "amministrazione-trasparente" in url_l or "amministrazionetrasparente" in url_l:
                s += 100
            if "amministrazione trasparente" in n or "amministrazione trasparente" in d:
                s += 60
            if "trasparente" in url_l:
                s += 30
            if "trasparenza" in url_l:
                s += 20
            if "trasparenza" in n or "trasparenza" in d:
                s += 10
            return s

        best_score: Dict[str, int] = {}
        with open(raw_file, 'r', encoding='utf-8') as f:
            # serv_amm.txt is tab separated
            reader = csv.DictReader(f, delimiter='\t')
            for row in reader:
                name = (row.get('nome_srv') or '').lower()
                desc = (row.get('des_srv') or '').lower()
                url = row.get('uri_srv') or ''
                code = row.get('cod_amm') or ''
                if code and url and ("trasparente" in name or "trasparente" in desc or "trasparenza" in name or "trasparenza" in desc):
                    sc = score(url, name, desc)
                    if sc <= 0:
                        continue
                    prev = best_score.get(code)
                    if prev is None or sc > prev:
                        best_score[code] = sc
                        at_links[code] = url

        # Save processed map to cache
        cache_path = "ipa_at_links_cache.txt"
        tmp = f"{cache_path}.tmp"
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write("cod_amm\turi_srv\n")
            for code, url in at_links.items():
                f.write(f"{code}\t{url}\n")
        os.replace(tmp, cache_path)
        
        self.transparency_map = at_links

    def search(self, query: str = "", limit: int = 10) -> List[Administration]:
        if not query:
            return self.data[:limit]

        query_norm = self.normalize_text(query)
        results = []
        for admin in self.data:
            if (query_norm in self.normalize_text(admin.name) or
                query_norm in self.normalize_text(admin.city) or
                query_norm in admin.code.lower()):
                results.append(admin)
                if len(results) >= limit:
                    break
        return results

    def find_by_code(self, code: str) -> Administration | None:
        for admin in self.data:
            if admin.code == code:
                return admin
        return None

    async def discover_transparency_url(self, code: str) -> str:
        # 0. Check persistent cache first — instant return
        cached = self.transparency_map.get(code)
        if cached:
            admin = self.find_by_code(code)
            if admin:
                admin.transparency_url = cached
            return cached

        admin = self.find_by_code(code)
        if not admin or not admin.website:
            return ""
        from urllib.parse import urljoin, urlparse

        website = (admin.website or "").rstrip('/')
        if not website.startswith('http'):
            website = 'https://' + website
        website = website.rstrip("/")

        # Common transparency paths — ordered by likelihood
        paths = [
            "/amministrazione-trasparente/",
            "/amministrazione-trasparente",
            "/amministrazionetrasparente/",
            "/amministrazionetrasparente",
            "/trasparenza/",
            "/trasparenza",
            "/at/",
            "/at",
        ]

        # Build candidate URLs
        candidates: list[str] = []
        if admin.transparency_url:
            candidates.append(urljoin(website + "/", admin.transparency_url.strip()))
        for p in paths:
            url = website + p
            if url not in candidates:
                candidates.append(url)

        # --- Helper: probe a single URL, return the resolved URL or None ---
        async def _probe(client: httpx.AsyncClient, url: str) -> Optional[str]:
            try:
                resp = await client.get(url, timeout=5.0)
                if resp.status_code >= 400:
                    return None
                body_l = (resp.text[:4000] or "").lower()
                url_l = str(resp.url).lower()
                parsed = urlparse(str(resp.url))
                is_homepage = (parsed.path or "").rstrip("/") in {"", "/"}
                if (
                    "amministrazione-trasparente" in url_l
                    or "amministrazionetrasparente" in url_l
                    or "/trasparenza" in url_l
                    or "/at/" in url_l
                    or url_l.endswith("/at")
                    or ("amministrazione trasparente" in body_l and not is_homepage)
                ):
                    return str(resp.url)
            except Exception:
                pass
            return None

        def _save_and_return(url: str) -> str:
            admin.transparency_url = url
            self.transparency_map[code] = url
            self._save_discovered_cache()
            return url

        # 1. Probe all candidate paths IN PARALLEL (5s timeout each)
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, verify=self.ssl_verify) as client:
            tasks = [_probe(client, c) for c in candidates]
            results = await asyncio.gather(*tasks, return_exceptions=True)

            # Score results: prefer /amministrazione-trasparente over /trasparenza
            for i, result in enumerate(results):
                if isinstance(result, str) and result:
                    return _save_and_return(result)

            # 2. Try parsing homepage for links (single request)
            try:
                resp = await client.get(website, timeout=5.0)
                if resp.status_code == 200:
                    from html.parser import HTMLParser

                    class _LinkParser(HTMLParser):
                        def __init__(self):
                            super().__init__()
                            self._href: str | None = None
                            self._text_parts: list[str] = []
                            self.links: list[tuple[str, str]] = []

                        def handle_starttag(self, tag, attrs):
                            if tag != "a":
                                return
                            href = None
                            for k, v in attrs:
                                if k == "href":
                                    href = v
                                    break
                            self._href = href
                            self._text_parts = []

                        def handle_endtag(self, tag):
                            if tag != "a":
                                return
                            if self._href:
                                text = ("".join(self._text_parts) or "").strip()
                                self.links.append((self._href, text))
                            self._href = None
                            self._text_parts = []

                        def handle_data(self, data):
                            if self._href is not None and data:
                                self._text_parts.append(data)

                    parser = _LinkParser()
                    parser.feed(resp.text)

                    best: str | None = None
                    best_score = -1
                    for href, text_raw in parser.links:
                        text = (text_raw or "").strip().lower()
                        href_l = (href or "").lower()
                        sc = 0
                        if "amministrazione-trasparente" in href_l or "amministrazionetrasparente" in href_l:
                            sc += 100
                        if "amministrazione trasparente" in text:
                            sc += 80
                        if "trasparenza" in text or "trasparenza" in href_l:
                            sc += 20
                        if sc <= 0:
                            continue
                        if sc > best_score:
                            best_score = sc
                            best = href
                    if best:
                        target_url = urljoin(website + "/", best)
                        try:
                            check_resp = await client.get(target_url, timeout=5.0)
                            if check_resp.status_code < 400:
                                return _save_and_return(str(check_resp.url))
                        except Exception:
                            pass
            except Exception as e:
                print(f"Error accessing website {website}: {e}")

        # 3. Fallback: append /amministrazione-trasparente as best guess
        final_fallback = website + "/amministrazione-trasparente/"
        return _save_and_return(final_fallback)
