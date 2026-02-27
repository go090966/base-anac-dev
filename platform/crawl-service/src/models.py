"""Modelli crawl-service."""
from typing import Optional
from pydantic import BaseModel


class CrawlRequest(BaseModel):
    url: str
    max_depth: int = 5
    file_types: list[str] = ["pdf"]
    limit: int = 500
    respect_robots: bool = True


class CrawlEntry(BaseModel):
    original_url: str
    archive_url: Optional[str] = None
    mimetype: Optional[str] = None
    statuscode: Optional[int] = None
    timestamp: Optional[str] = None
    depth: int = 0


class CrawlResponse(BaseModel):
    entries: list[CrawlEntry]
    total: int
    root_url: str
    pages_visited: int
