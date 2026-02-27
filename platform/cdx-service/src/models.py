"""Pydantic models for CDX Service."""
from pydantic import BaseModel, Field
from typing import Optional


class DiscoverRequest(BaseModel):
    url: str = Field(..., description="URL base da cercare su CDX")
    file_types: list[str] = Field(default=["pdf"], description="Estensioni file (pdf, docx, xlsx...)")
    scan_mode: str = Field(default="path", description="'path' o 'domain'")
    limit: int = Field(default=500, ge=1, le=5000)
    start_date: Optional[str] = Field(None, description="Data inizio YYYY-MM-DD")
    end_date: Optional[str] = Field(None, description="Data fine YYYY-MM-DD")


class CdxEntry(BaseModel):
    original_url: str
    archive_url: str
    timestamp: str
    mimetype: str
    statuscode: str
    digest: str
    length: int
    filename: Optional[str] = None
    extension: Optional[str] = None


class DiscoverResponse(BaseModel):
    url: str
    total: int
    entries: list[CdxEntry]
    stats: dict = Field(default_factory=dict)


class AvailabilityResponse(BaseModel):
    url: str
    available: bool
    archive_url: Optional[str] = None
    timestamp: Optional[str] = None
