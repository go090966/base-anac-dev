"""Configuration module for GDELT News Analyzer"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_PATH = DATA_DIR / "corruption_predictor.pkl"
DB_PATH = DATA_DIR / "news_analyzer.duckdb"

# API Configuration
GDELT_API_BASE = "https://api.gdeltproject.org/api/v2/doc/doc"
GDELT_TIMEOUT = 30

# NewsData.io Configuration
NEWSDATA_API_KEY = os.getenv("NEWSDATA_API_KEY", "")
NEWSDATA_API_BASE = "https://newsdata.io/api/1/latest"
NEWSDATA_TIMEOUT = 20

# News Processing
NEWS_KEYWORDS = {
    "corruption": [
        "corruzione", "tangenti", "malaffare", "corrotto", "bustarella",
        "concussione", "peculato", "abuso d'ufficio", "traffico di influenze",
        "corruzione pubblica", "reato di corruzione"
    ],
    "procurement": [
        "appalti", "appalto", "gara", "gare d'appalto", "contratti pubblici",
        "contratto pubblico", "aggiudicazione", "affidamento", "bando di gara",
        "offerta", "subappalto", "stazione appaltante", "codice degli appalti",
        "cig", "anac", "anticorruzione", "commissione di gara"
    ],
    "fraud": [
        "frode", "frodi", "irregolarità", "illecito", "reato", "truffa",
        "appropriazione indebita", "falso in atto pubblico", "false fatture",
        "riciclaggio", "evasione fiscale"
    ],
    "investigation": [
        "inchiesta", "indagine", "arresto", "sequestro", "processo",
        "perquisizione", "intercettazione", "gip", "procura", "magistratura",
        "condanna", "rinvio a giudizio", "misura cautelare", "custodia cautelare",
        "operazione antimafia"
    ],
    "public_admin": [
        "pubblica amministrazione", "ministero", "comune", "provincia",
        "regione", "asl", "ente pubblico", "dirigente pubblico", "funzionario",
        "rup", "responsabile del procedimento"
    ]
}

# English equivalents used in GDELT queries (GDELT indexes mostly in English)
NEWS_KEYWORDS_EN = {
    "corruption": ["corruption", "bribery", "kickback", "fraud", "misconduct"],
    "procurement": ["procurement", "tender", "contract", "public works", "bid rigging"],
    "investigation": ["investigation", "arrest", "indictment", "trial", "scandal"]
}

# Default search parameters
DEFAULT_TIMESPAN = "90d"  # 90 days
DEFAULT_MAX_RECORDS = 150
SENTIMENT_ANALYSIS_WINDOW = 30  # days

# ML Model
MODEL_CONFIG = {
    "algorithm": "ridge",
    "alpha": 1.0,
    "normalize": True,
    "cv_folds": 5,
    "test_size": 0.2,
}

# DuckDB
DATABASE_URL = f"duckdb:///{DB_PATH}"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "<level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"

# Redis Cache Configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
REDIS_CACHE_TTL = int(os.getenv("REDIS_CACHE_TTL", "3600"))  # 1 hour
REDIS_PUBLICATION_TTL = int(os.getenv("REDIS_PUBLICATION_TTL", "86400"))  # 24 hours
REDIS_FALLBACK_ENABLED = os.getenv("REDIS_FALLBACK_ENABLED", "true").lower() == "true"

# PA Municipality Mapping (Italian PA codes)
PA_REGIONS = {
    "lazio": ["rm", "frosinone", "latina", "rieti", "viterbo"],
    "lombardia": ["mi", "bergamo", "brescia", "como", "cremona", "lecco", "lodi", "monza", "pavia", "sondrio", "varese"],
    "campania": ["na", "avellino", "benevento", "caserta", "salerno"],
    "sicilia": ["pa", "ag", "caltanissetta", "catania", "enna", "messina", "ragusa", "siracusa", "trapani"],
    "veneto": ["venezia", "belluno", "padova", "rovigo", "treviso", "udine", "verona", "vicenza"],
    "piemonte": ["torino", "alessandria", "asti", "biella", "cuneo", "novara", "vercelli"],
    "emilia_romagna": ["bologna", "ferrara", "forlì", "modena", "parma", "piacenza", "ravenna", "reggio emilia", "rimini"],
    "toscana": ["firenze", "arezzo", "grosseto", "livorno", "lucca", "massa", "pisa", "pistoia", "prato", "siena"],
    "marche": ["ancona", "ascoli", "camerino", "fano", "jesi", "macerata", "pesaro", "urbino"],
    "umbria": ["perugia", "assisi", "foligno", "gubbio", "spoleto", "terni", "todi"],
    "abruzzo": ["chieti", "l'aquila", "pescara", "teramo"],
    "molise": ["campobasso", "isernia"],
    "basilicata": ["matera", "potenza"],
    "calabria": ["cosenza", "catanzaro", "crotone", "messina", "reggio di calabria", "vibo valentia"],
    "puglia": ["bari", "brindisi", "foggia", "lecce", "taranto"],
    "sardegna": ["cagliari", "nuoro", "oristano", "sassari"],
    "valle_aosta": ["aosta"],
    "friuli_venezia_giulia": ["trieste", "gorizia", "pordenone", "udine"]
}

# News sources quality weights
SOURCE_WEIGHTS = {
    "corriere.it": 1.0,
    "repubblica.it": 1.0,
    "ansa.it": 0.95,
    "ilsole24ore.com": 0.95,
    "ilpost.it": 0.85,
    "lastampa.it": 0.9,
    "rainews.it": 0.9,
    "open.online": 0.8,
}
