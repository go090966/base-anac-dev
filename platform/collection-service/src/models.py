"""Pydantic models for Collection Service."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class CollectionConfig(BaseModel):
    file_types: list[str] = Field(default=["pdf"])
    scan_mode: str = "path"
    metadata_level: str = "cdx"
    date_from: Optional[str] = None
    date_to: Optional[str] = None
    url_limit: int = 500


class CollectionCreate(BaseModel):
    pa_id: str
    pa_name: Optional[str] = None
    name: str
    root_url: str
    source: str = Field(default="cdx", pattern="^(cdx|live|manual)$")
    config: CollectionConfig = Field(default_factory=CollectionConfig)


class CollectionUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    config: Optional[CollectionConfig] = None


class Collection(BaseModel):
    id: str
    pa_id: str
    pa_name: Optional[str] = None
    name: str
    root_url: str
    source: str
    status: str = "created"
    created_at: str = ""
    updated_at: str = ""
    created_by: Optional[str] = None
    stats: dict = Field(default_factory=dict)
    config: CollectionConfig = Field(default_factory=CollectionConfig)


class UrlEntryUserMetadata(BaseModel):
    tags: Optional[list[str]] = None
    notes: Optional[str] = None
    review_status: Optional[str] = None
    validity: Optional[str] = None
    custom_fields: Optional[dict] = None


class BulkTagRequest(BaseModel):
    url_ids: list[str]
    tags: list[str]


class BulkDeleteRequest(BaseModel):
    url_ids: list[str]
