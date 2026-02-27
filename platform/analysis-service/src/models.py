"""Modelli analysis-service."""
from typing import Optional
from pydantic import BaseModel


class AnalysisRequest(BaseModel):
    collection_id: str
    analysis_type: str = "compliance"  # compliance | completeness | bilancio


class ComplianceResult(BaseModel):
    """Risultato analisi compliance d.lgs. 33/2013."""
    total_sections: int = 0
    covered_sections: int = 0
    coverage_pct: float = 0
    missing_sections: list[dict] = []
    covered_details: list[dict] = []


class BilanciResult(BaseModel):
    """Risultato analisi bilancio."""
    found: bool = False
    documents: list[dict] = []
    years_covered: list[int] = []
    completeness_score: float = 0


class SchemaEvalResult(BaseModel):
    """Risultato valutazione schema AT."""
    score: float = 0
    max_score: float = 100
    issues: list[dict] = []
    recommendations: list[str] = []
