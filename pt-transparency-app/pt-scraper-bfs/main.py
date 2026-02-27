from __future__ import annotations

import asyncio
import os

from contextlib import asynccontextmanager
from fastapi.staticfiles import StaticFiles

from api import create_app
from ipa import IPAService


ipa_service = IPAService()

_sync_on_start = os.environ.get("IPA_SYNC_ON_START", "true").strip().lower() not in ("0", "false", "no", "off")


@asynccontextmanager
async def lifespan(app):
    if _sync_on_start and len(ipa_service.data) < 100:
        asyncio.create_task(ipa_service.check_and_sync())
    yield


app = create_app(ipa_service, lifespan=lifespan)
app.mount("/", StaticFiles(directory="web", html=True), name="web")
