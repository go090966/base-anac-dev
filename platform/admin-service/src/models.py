"""Modelli admin-service."""
from typing import Optional
from pydantic import BaseModel


class Tabella1Section(BaseModel):
    """Sezione della Tabella 1 — d.lgs. 33/2013."""
    code: str                # es. "1.1"
    label_l1: str            # sezione primo livello
    label_l2: Optional[str] = None  # sotto-sezione
    description: Optional[str] = None
    normativa: Optional[str] = None  # riferimento normativo


class Tabella1Update(BaseModel):
    sections: list[Tabella1Section]


class AdminConfig(BaseModel):
    """Configurazione globale della piattaforma."""
    key: str
    value: dict
    description: Optional[str] = None


class TemplateConfig(BaseModel):
    """Template per configurazione collezioni."""
    name: str
    description: Optional[str] = None
    source: str = "cdx"
    config: dict = {}
    tags: list[str] = []


class ServiceHealth(BaseModel):
    name: str
    url: str
    status: str = "unknown"
    response_time_ms: float = 0
    error: Optional[str] = None


class AuditEntry(BaseModel):
    action: str
    resource: str
    resource_id: Optional[str] = None
    details: Optional[dict] = None
    user: Optional[str] = None
