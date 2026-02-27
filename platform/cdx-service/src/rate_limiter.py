"""Thread-safe rate limiter per le richieste alla Wayback Machine."""
import asyncio
import os
import time
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter asincrono con sliding window."""

    def __init__(self):
        self.max_requests = int(os.getenv("RATE_LIMIT_REQUESTS", "12"))
        self.delay = float(os.getenv("RATE_LIMIT_DELAY", "5.0"))
        self._lock = asyncio.Lock()
        self._last_request_time = 0.0
        self._request_count = 0
        self._window_start = time.monotonic()

    async def acquire(self):
        """Attende se necessario per rispettare il rate limit."""
        async with self._lock:
            now = time.monotonic()

            # Reset finestra ogni 60 secondi
            if now - self._window_start >= 60:
                self._window_start = now
                self._request_count = 0

            # Se abbiamo raggiunto il limite, attendiamo
            if self._request_count >= self.max_requests:
                wait_time = 60 - (now - self._window_start)
                if wait_time > 0:
                    logger.debug(f"Rate limit reached, waiting {wait_time:.1f}s")
                    await asyncio.sleep(wait_time)
                self._window_start = time.monotonic()
                self._request_count = 0

            # Delay tra richieste consecutive
            elapsed = now - self._last_request_time
            if elapsed < self.delay:
                await asyncio.sleep(self.delay - elapsed)

            self._last_request_time = time.monotonic()
            self._request_count += 1

    def stats(self) -> dict:
        now = time.monotonic()
        return {
            "max_requests_per_minute": self.max_requests,
            "delay_between_requests": self.delay,
            "requests_in_window": self._request_count,
            "window_remaining_seconds": max(0, 60 - (now - self._window_start)),
        }
