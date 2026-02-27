"""Modelli tree-service."""
from typing import Optional
from pydantic import BaseModel


class ClassifyEntry(BaseModel):
    url: str
    title: Optional[str] = ""
    path_text: Optional[str] = ""


class ClassifyRequest(BaseModel):
    entries: list[ClassifyEntry]


class ClassifyResult(BaseModel):
    url: str
    at_section_l1: Optional[str] = None
    at_section_l2: Optional[str] = None
    confidence: float = 0
    match_method: str = ""
    path_text: str = ""


class TreeEntry(BaseModel):
    url: str
    at_section_l1: Optional[str] = None
    at_section_l2: Optional[str] = None
    kind: str = "file"
    parent_url: Optional[str] = None
    filename: Optional[str] = None
    extension: Optional[str] = None
    size: int = 0
    timestamp: Optional[str] = None


class BuildTreeRequest(BaseModel):
    entries: list[TreeEntry]


class TreeNode(BaseModel):
    label: str
    code: Optional[str] = None
    kind: str = "folder"  # folder | file | section
    url: Optional[str] = None
    children: list["TreeNode"] = []
    metadata: dict = {}

TreeNode.model_rebuild()
