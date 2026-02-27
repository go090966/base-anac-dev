"""Client per l'Indice delle Pubbliche Amministrazioni (IPA) via CKAN."""
import os
import json
import logging
from typing import Optional

import httpx
import redis.asyncio as aioredis

from .models import PASearchResult, PADetail

logger = logging.getLogger(__name__)

IPA_CKAN_BASE = "https://www.indicepa.gov.it/ipa-dati/datastore/search"
IPA_RESOURCE_ID = "d09adf99-dc10-4349-8c53-27b1e5aa97b6"  # dataset amministrazioni
CACHE_TTL = 86400  # 24 ore


class IPAClient:
    """Client per ricerche IPA con caching Redis."""

    def __init__(self):
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/1")
        self._redis = aioredis.from_url(redis_url, decode_responses=True)
        self._http = httpx.AsyncClient(timeout=30, follow_redirects=True)

    async def close(self):
        await self._http.aclose()
        await self._redis.aclose()

    async def search(self, query: str, limit: int = 20) -> list[PASearchResult]:
        """Cerca PA nell'indice IPA."""
        cache_key = f"ipa:search:{query.lower()}:{limit}"
        cached = await self._redis.get(cache_key)
        if cached:
            return [PASearchResult(**r) for r in json.loads(cached)]

        try:
            params = {
                "resource_id": IPA_RESOURCE_ID,
                "q": query,
                "limit": limit,
            }
            resp = await self._http.get(IPA_CKAN_BASE, params=params)
            resp.raise_for_status()
            data = resp.json()

            records = data.get("result", {}).get("records", [])
            results = []
            for rec in records:
                results.append(PASearchResult(
                    cod_amm=rec.get("cod_amm", ""),
                    des_amm=rec.get("des_amm", ""),
                    comune=rec.get("Comune", rec.get("comune")),
                    regione=rec.get("Regione", rec.get("regione")),
                    sito_istituzionale=rec.get("sito_istituzionale"),
                    tipologia=rec.get("tipologia"),
                ))

            await self._redis.setex(
                cache_key, CACHE_TTL,
                json.dumps([r.model_dump() for r in results])
            )
            return results

        except httpx.HTTPError as e:
            logger.error(f"IPA search failed: {e}")
            return []

    async def get_detail(self, pa_id: str) -> Optional[PADetail]:
        """Restituisce i dettagli di una PA per codice IPA."""
        cache_key = f"ipa:detail:{pa_id}"
        cached = await self._redis.get(cache_key)
        if cached:
            return PADetail(**json.loads(cached))

        try:
            params = {
                "resource_id": IPA_RESOURCE_ID,
                "filters": json.dumps({"cod_amm": pa_id}),
                "limit": 1,
            }
            resp = await self._http.get(IPA_CKAN_BASE, params=params)
            resp.raise_for_status()
            data = resp.json()

            records = data.get("result", {}).get("records", [])
            if not records:
                return None

            rec = records[0]
            detail = PADetail(
                cod_amm=rec.get("cod_amm", ""),
                des_amm=rec.get("des_amm", ""),
                comune=rec.get("Comune", rec.get("comune")),
                regione=rec.get("Regione", rec.get("regione")),
                provincia=rec.get("Provincia", rec.get("provincia")),
                cap=rec.get("cap"),
                indirizzo=rec.get("indirizzo"),
                cf=rec.get("Cf", rec.get("cf")),
                sito_istituzionale=rec.get("sito_istituzionale"),
                tipologia=rec.get("tipologia"),
                mail=rec.get("mail1"),
                pec=rec.get("mail2"),
            )

            await self._redis.setex(cache_key, CACHE_TTL, detail.model_dump_json())
            return detail

        except httpx.HTTPError as e:
            logger.error(f"IPA detail failed for {pa_id}: {e}")
            return None

    async def sync_cache(self) -> int:
        """Sincronizza la cache scaricando tutte le PA."""
        count = 0
        offset = 0
        batch_size = 500

        while True:
            try:
                params = {
                    "resource_id": IPA_RESOURCE_ID,
                    "limit": batch_size,
                    "offset": offset,
                }
                resp = await self._http.get(IPA_CKAN_BASE, params=params)
                resp.raise_for_status()
                records = resp.json().get("result", {}).get("records", [])

                if not records:
                    break

                pipe = self._redis.pipeline()
                for rec in records:
                    cod = rec.get("cod_amm", "")
                    if cod:
                        pipe.setex(
                            f"ipa:detail:{cod}", CACHE_TTL,
                            json.dumps(rec)
                        )
                        count += 1
                await pipe.execute()

                offset += batch_size
                if len(records) < batch_size:
                    break

            except httpx.HTTPError as e:
                logger.error(f"IPA sync failed at offset {offset}: {e}")
                break

        logger.info(f"IPA sync completed: {count} records cached")
        return count
