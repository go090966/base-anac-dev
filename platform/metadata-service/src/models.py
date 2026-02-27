"""Pydantic models for Metadata Service."""
from pydantic import BaseModel
from typing import Optional


class UrlRef(BaseModel):
    url: str
    archive_url: Optional[str] = None
    mimetype: Optional[str] = None


class HttpEnrichRequest(BaseModel):
    entries: list[UrlRef]


class HttpEnrichResponse(BaseModel):
    results: list[dict]


class FileEnrichRequest(BaseModel):
    entries: list[UrlRef]


class FileEnrichResponse(BaseModel):
    results: list[dict]


class SingleExtractRequest(BaseModel):
    url: str
    archive_url: Optional[str] = None
    mimetype: Optional[str] = None


class SingleExtractResponse(BaseModel):
    url: str
    http_metadata: Optional[dict] = None
    file_metadata: Optional[dict] = None
