"""Services module"""
from app.services.gdelt_client import GDELTClient
from app.services.newsdata_client import NewsDataClient
from app.services.sentiment_analyzer import SentimentAnalyzer
from app.services.ml_predictor import CorruptionPredictor
from app.services.duckdb_store import NewsStore

__all__ = [
    "GDELTClient",
    "NewsDataClient",
    "SentimentAnalyzer",
    "CorruptionPredictor",
    "NewsStore"
]
