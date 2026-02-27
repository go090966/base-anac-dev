"""Job Manager — traccia operazioni async tramite PostgreSQL."""
import os
import uuid
import logging
from datetime import datetime, timezone
from typing import Optional

import asyncpg

logger = logging.getLogger(__name__)

PG_DSN = os.getenv("POSTGRES_URL", "postgresql://platform:platform_secret@postgres:5432/platform")


class JobManager:
    """Gestisce la tabella `jobs` in PostgreSQL."""

    def __init__(self):
        self._pool: Optional[asyncpg.Pool] = None

    async def init(self):
        self._pool = await asyncpg.create_pool(PG_DSN, min_size=2, max_size=10)

    async def close(self):
        if self._pool:
            await self._pool.close()

    async def create_job(self, job_type: str, collection_id: str) -> str:
        job_id = str(uuid.uuid4())
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO jobs (id, type, status, collection_id, progress, message, created_at, updated_at)
                VALUES ($1, $2, 'running', $3, 0, 'Avviato', $4, $4)
                """,
                job_id, job_type, collection_id,
                datetime.now(timezone.utc),
            )
        return job_id

    async def update_progress(self, job_id: str, progress: int, message: str = ""):
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE jobs SET progress = $2, message = $3, updated_at = $4
                WHERE id = $1
                """,
                job_id, min(progress, 100), message,
                datetime.now(timezone.utc),
            )

    async def complete_job(self, job_id: str, total: int = 0):
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE jobs SET status = 'completed', progress = 100,
                    message = $2, completed_at = $3, updated_at = $3
                WHERE id = $1
                """,
                job_id, f"Completato: {total} elementi processati",
                datetime.now(timezone.utc),
            )

    async def fail_job(self, job_id: str, error: str):
        async with self._pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE jobs SET status = 'failed', error_details = $2::jsonb,
                    completed_at = $3, updated_at = $3
                WHERE id = $1
                """,
                job_id, f'{{"error": "{error}"}}',
                datetime.now(timezone.utc),
            )

    async def get_job(self, job_id: str) -> Optional[dict]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow("SELECT * FROM jobs WHERE id = $1", job_id)
            if not row:
                return None
            return dict(row)

    async def list_jobs(self, collection_id: Optional[str] = None, limit: int = 20) -> list[dict]:
        async with self._pool.acquire() as conn:
            if collection_id:
                rows = await conn.fetch(
                    "SELECT * FROM jobs WHERE collection_id = $1 ORDER BY created_at DESC LIMIT $2",
                    collection_id, limit,
                )
            else:
                rows = await conn.fetch(
                    "SELECT * FROM jobs ORDER BY created_at DESC LIMIT $1", limit,
                )
            return [dict(r) for r in rows]
