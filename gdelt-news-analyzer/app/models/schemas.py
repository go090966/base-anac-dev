"""Pydantic models for API responses"""
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime

class ArticleInfo(BaseModel):
    """Single news article"""
    url: str
    title: str
    date: Optional[datetime] = None
    source_domain: str
    source_country: str
    tone: float = Field(..., ge=-100, le=100)
    language: str
    themes: List[str] = []
    keywords: List[str] = []
    news_source: Optional[str] = None  # "gdelt" | "newsdata"

class TimelineEntry(BaseModel):
    """Timeline data point"""
    date: str
    coverage_volume: float = Field(..., description="% of global coverage")
    articles_count: int
    avg_tone: Optional[float] = None

class SentimentData(BaseModel):
    """Sentiment analysis result"""
    avg_tone: float
    tone_distribution: Dict[str, int]
    top_themes: List[str]
    top_keywords: List[str]
    coverage_trend: str  # "increasing", "decreasing", "stable"

class FeatureContribution(BaseModel):
    """ML feature importance"""
    sentiment_impact: float
    keyword_frequency_impact: float
    tone_volatility_impact: float
    coverage_change_impact: float

class PredictionResult(BaseModel):
    """Corruption Index prediction"""
    predicted_ci: float = Field(..., ge=0.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0, description="R² score")
    drivers: FeatureContribution
    warning: Optional[str] = None
    interpretation: str
    
class TimelineResponse(BaseModel):
    """Timeline query response"""
    codice_fiscale_sa: str
    timespan: str
    dates: List[str]
    coverage_volume: List[float]
    articles_count: List[int]
    avg_tone_per_day: List[Optional[float]]

class SentimentResponse(BaseModel):
    """Sentiment query response"""
    codice_fiscale_sa: str
    avg_tone: float
    tone_distribution: Dict[str, int]
    top_themes: List[str]
    top_keywords: List[str]
    coverage_trend: str
    total_articles: int
    analysis_period: str

class ArticlesResponse(BaseModel):
    """Articles list response"""
    codice_fiscale_sa: str
    articles: List[ArticleInfo]
    total_found: int
    period: str
    page: int = 1
    page_size: int = 20
    has_more: bool = False

class PredictionResponse(BaseModel):
    """Prediction endpoint response"""
    codice_fiscale_sa: str
    predicted_ci: float
    confidence: float
    drivers: FeatureContribution
    interpretation: str
    warning: Optional[str] = None
    model_version: str
    last_updated: datetime

class AiAnalysisResponse(BaseModel):
    """AI deep-analysis of media sentiment for a PA (via Groq)"""
    codice_fiscale_sa: str
    pa_name: str
    timespan: str
    lines: List[str]            # exactly 10 analytical points
    sentiment_verdict: str      # positivo | misto | neutro | critico
    risk_level: str             # basso | medio | alto | critico
    generated_at: str
    model_used: str

class RssArticle(BaseModel):
    """Articolo estratto da feed RSS con full-text via Trafilatura"""
    url: str
    title: str
    author: Optional[str] = ""
    date: str
    description: Optional[str] = ""
    snippet: Optional[str] = ""       # estratto intorno alla prima keyword
    source_name: str
    tags: List[str] = []
    keywords_found: List[str] = []    # keyword corruzione trovate nell'articolo
    has_full_text: bool = False        # True se Trafilatura ha estratto il corpo

class RssScanSourceDetail(BaseModel):
    name: str
    url: str
    found: int
    error: Optional[str] = None

class RssScanResponse(BaseModel):
    """Risposta endpoint /rss-scan"""
    codice_fiscale_sa: str
    pa_name: str
    articles: List[RssArticle]
    sources_scanned: int
    extracted_count: int          # articoli con full-text via Trafilatura
    scan_time_s: float
    sources_detail: List[RssScanSourceDetail]
    cached: bool = False
    scanned_at: str
