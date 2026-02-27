from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class NodeType(str, Enum):
    page = "page"
    file = "file"


class TreeNode(BaseModel):
    title: str
    url: str
    type: NodeType = NodeType.page
    children: List["TreeNode"] = Field(default_factory=list)
    meta: Dict[str, Any] = Field(default_factory=dict)


class CrawlTreeRequest(BaseModel):
    url: str
    max_pages: int = 30
    depth_limit: int = 4
    throttle_ms: int = 120
    resume: bool = False
    index: bool = True


class CrawlStats(BaseModel):
    job_id: str
    root_url: str
    started_at: datetime
    finished_at: datetime
    visited_pages: int
    discovered_nodes: int
    indexed_nodes: int
    failed_nodes: int
    status: str


class CrawlTreeResponse(BaseModel):
    job_id: str
    status: str
    stats: Optional[CrawlStats] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
