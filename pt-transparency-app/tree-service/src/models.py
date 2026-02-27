from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, HttpUrl


class NodeType(str, Enum):
    page = "page"
    file = "file"


class NodeMeta(BaseModel):
    page_title: Optional[str] = None
    anchor_text: Optional[str] = None
    author: Optional[str] = None
    last_modified: Optional[str] = None


class TreeNode(BaseModel):
    title: str
    url: Optional[str] = None
    type: NodeType
    children: List["TreeNode"] = Field(default_factory=list)
    meta: Optional[Dict[str, Any]] = None


class CrawlTreeRequest(BaseModel):
    url: HttpUrl
    max_pages: int = Field(default=300, ge=1, le=5000)
    depth_limit: int = Field(default=5, ge=1, le=20)
    throttle_ms: int = Field(default=250, ge=0, le=5000)
    resume: bool = False
    index: bool = True


class CrawlStats(BaseModel):
    job_id: str
    root_url: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    visited_pages: int = 0
    discovered_nodes: int = 0
    indexed_nodes: int = 0
    failed_nodes: int = 0
    status: str = "running"


class CrawlTreeResponse(BaseModel):
    job_id: str
    status: str
    stats: CrawlStats


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
