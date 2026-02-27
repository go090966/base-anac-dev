"""CKAN sync and transparency links discovery."""

from __future__ import annotations

import asyncio
import csv
import json
import os
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple
from urllib.parse import urljoin, urlparse

import httpx

from .ipa_store import IPAStore, _parse_cache_file


_CKAN_ADMIN_URL = "https://www.indicepa.gov.it/ipa-dati/api/3/action/package_show?id=amministrazioni"

DISCOVERED_CACHE_FILE = "ipa_discovered_urls.json"


def _load_discovered_cache() -> Dict[str, str]:
    if os.path.exists(DISCOVERED_CACHE_FILE):
        try:
            with open(DISCOVERED_CACHE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                print(f"[ipa-sync] Loaded {len(data)} discovered URLs from JSON cache")
                return data
        except Exception as e:
            print(f"[ipa-sync] Error loading discovered cache: {e}")
    return {}


def _save_discovered_cache(cache: Dict[str, str]) -> None:
    try:
        tmp = f"{DISCOVERED_CACHE_FILE}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cache, f, ensure_ascii=False)
        os.replace(tmp, DISCOVERED_CACHE_FILE)
    except Exception as e:
        print(f"[ipa-sync] Error saving discovered cache: {e}")


async def check_and_sync(store: IPAStore) -> None:
    ssl_verify = os.environ.get("IPA_SSL_VERIFY", "1").strip().lower() not in ("0", "false", "no", "off")
    print("[ipa-sync] Checking IPA OpenData...")
    try:
        remote_url, remote_time = await _check_ckan(_CKAN_ADMIN_URL, ssl_verify)
        if remote_url:
            await _sync_file(remote_url, "ipa_data_cache.txt", remote_time, ssl_verify)

        # Load discovered URLs from persistent JSON cache
        discovered = _load_discovered_cache()
        if discovered:
            store.transparency_map.update(discovered)

        if os.path.exists("ipa_data_cache.txt"):
            admins = _parse_cache_file("ipa_data_cache.txt", store.transparency_map)
            store.reload(admins)
            print(f"[ipa-sync] Sync complete. Total admins: {store.count}")
    except Exception as e:
        print(f"[ipa-sync] Sync failed: {e}")
        import traceback
        traceback.print_exc()


async def discover_transparency_url(store: IPAStore, code: str) -> str:
    # 1. Check persistent JSON cache first (instant)
    discovered = _load_discovered_cache()
    if code in discovered:
        url = discovered[code]
        admin = store.find_by_code(code)
        if admin:
            admin.transparency_url = url
        return url

    # 2. Check in-memory transparency_map
    if code in store.transparency_map:
        url = store.transparency_map[code]
        admin = store.find_by_code(code)
        if admin:
            admin.transparency_url = url
        # Persist to JSON cache
        discovered[code] = url
        _save_discovered_cache(discovered)
        return url

    admin = store.find_by_code(code)
    if not admin or not admin.website:
        return ""

    ssl_verify = os.environ.get("IPA_SSL_VERIFY", "1").strip().lower() not in ("0", "false", "no", "off")
    website = (admin.website or "").rstrip("/")
    if not website.startswith("http"):
        website = "https://" + website
    website = website.rstrip("/")

    paths = [
        "/amministrazione-trasparente/",
        "/amministrazione-trasparente",
        "/amministrazionetrasparente/",
        "/trasparenza/",
        "/trasparenza",
    ]

    candidates: List[str] = []
    if admin.transparency_url:
        candidates.append(urljoin(website + "/", admin.transparency_url.strip()))
    for p in paths:
        candidates.append(website + p)

    # 3. Parallel probing (much faster than sequential)
    async def _probe(client: httpx.AsyncClient, url: str) -> Optional[str]:
        try:
            resp = await client.get(url, timeout=5.0)
            if resp.status_code >= 400:
                return None
            url_l = str(resp.url).lower()
            body_l = (resp.text or "").lower()[:5000]
            parsed = urlparse(str(resp.url))
            is_homepage = (parsed.path or "").rstrip("/") in {"", "/"}
            if (
                "amministrazione-trasparente" in url_l
                or "amministrazionetrasparente" in url_l
                or "/trasparenza" in url_l
                or ("amministrazione trasparente" in body_l and not is_homepage)
            ):
                return str(resp.url)
        except Exception:
            pass
        return None

    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, verify=ssl_verify) as client:
        # Parallel probe all candidates
        tasks = [_probe(client, cand) for cand in candidates]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        for r in results:
            if isinstance(r, str) and r:
                admin.transparency_url = r
                # Save to persistent cache
                discovered[code] = r
                _save_discovered_cache(discovered)
                return r

        # Try homepage link discovery as fallback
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
                    if "amministrazione-trasparente" in href_l:
                        sc += 100
                    if "amministrazione trasparente" in text:
                        sc += 80
                    if "trasparenza" in text or "trasparenza" in href_l:
                        sc += 20
                    if sc > best_score:
                        best_score = sc
                        best = href
                if best and best_score > 0:
                    target_url = urljoin(website + "/", best)
                    try:
                        check_resp = await client.get(target_url, timeout=5.0)
                        if check_resp.status_code < 400:
                            admin.transparency_url = str(check_resp.url)
                            # Save to persistent cache
                            discovered[code] = admin.transparency_url
                            _save_discovered_cache(discovered)
                            return admin.transparency_url
                    except Exception:
                        pass
        except Exception:
            pass

    final_fallback = website + "/amministrazione-trasparente/"
    admin.transparency_url = final_fallback
    # Save fallback to persistent cache too
    discovered[code] = final_fallback
    _save_discovered_cache(discovered)
    return final_fallback


# ----------------------------------------------------------------
# Internal helpers
# ----------------------------------------------------------------

async def _check_ckan(api_url: str, ssl_verify: bool) -> Tuple[Optional[str], datetime]:
    async with httpx.AsyncClient(timeout=15.0, verify=ssl_verify) as client:
        try:
            resp = await client.get(api_url)
            resp.raise_for_status()
            data = resp.json()
            if not data.get("success"):
                return None, datetime.now(timezone.utc)
            result = data["result"]
            mod_time = datetime.fromisoformat(result["metadata_modified"].replace("Z", "+00:00"))
            download_url = next(
                (res["url"] for res in result.get("resources", []) if res.get("format", "").upper() in ["TXT", "CSV"]),
                None,
            )
            return download_url, mod_time
        except Exception as e:
            print(f"[ipa-sync] Error checking CKAN {api_url}: {e}")
            return None, datetime.now(timezone.utc)


async def _sync_file(url: str, local_path: str, remote_time: datetime, ssl_verify: bool) -> None:
    use_remote = False
    if os.path.exists(local_path):
        local_time = datetime.fromtimestamp(os.path.getmtime(local_path), tz=timezone.utc)
        if remote_time.tzinfo is None:
            remote_time = remote_time.replace(tzinfo=timezone.utc)
        if local_time < remote_time:
            use_remote = True
    else:
        use_remote = True

    if use_remote:
        print(f"[ipa-sync] Downloading {url} to {local_path}...")
        async with httpx.AsyncClient(timeout=120.0, verify=ssl_verify) as client:
            resp = await client.get(url)
            resp.raise_for_status()
            ct = (resp.headers.get("content-type") or "").lower()
            if "text/html" in ct:
                raise RuntimeError(f"Unexpected content-type: {ct}")
            tmp = f"{local_path}.tmp"
            with open(tmp, "wb") as f:
                f.write(resp.content)
            os.replace(tmp, local_path)
