# Configurazione avanzata per Wayback Machine API Test Application
# Modifica questi parametri per personalizzare il comportamento dell'applicazione

from typing import List, Dict, Any

# Configurazione API
API_TIMEOUT: int = 30  # Timeout in secondi per le richieste API
MAX_RETRIES: int = 3   # Numero massimo di tentativi per richieste fallite
REQUEST_DELAY: int = 1 # Delay in secondi tra richieste consecutive

# Configurazione CDX API
CDX_DEFAULT_LIMIT: int = 100        # Limite predefinito per risultati CDX
CDX_MAX_LIMIT: int = 1000          # Limite massimo per risultati CDX
CDX_DEFAULT_COLLAPSE: str = "urlkey"  # Tipo di collapse predefinito

# Configurazione Logging
LOG_LEVEL: str = "INFO"            # Livello di logging: DEBUG, INFO, WARNING, ERROR
LOG_FORMAT: str = "%(asctime)s | %(levelname)8s | %(name)s | %(message)s"
LOG_DATE_FORMAT: str = "%Y-%m-%d %H:%M:%S"
LOG_FILE_MAX_SIZE: int = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT: int = 5          # Numero di file di backup

# Configurazione Streamlit
STREAMLIT_PAGE_TITLE: str = "Wayback Machine API Tester"
STREAMLIT_PAGE_ICON: str = "🕰️"
STREAMLIT_LAYOUT: str = "wide"      # "centered" o "wide"
STREAMLIT_SIDEBAR_STATE: str = "expanded"  # "expanded" o "collapsed"

# Configurazione UI
DEFAULT_THEME: str = "light"       # "light" o "dark"
SHOW_ADVANCED_OPTIONS: bool = True   # Mostra opzioni avanzate per default
AUTO_REFRESH_LOGS: bool = True      # Aggiornamento automatico dei log
REFRESH_INTERVAL: int = 5          # Intervallo di aggiornamento in secondi

# Configurazione Analytics
MAX_HISTORY_ENTRIES: int = 1000    # Numero massimo di entry nella cronologia
SHOW_PERFORMANCE_METRICS: bool = True  # Mostra metriche di performance
EXPORT_FORMAT: str = "csv"         # Formato di export: "csv", "json", "xlsx"

# Configurazione Cache
ENABLE_CACHE: bool = True           # Abilita cache di Streamlit
CACHE_TTL: int = 300              # Time-to-live della cache in secondi

# URL predefiniti per test rapidi
QUICK_TEST_URLS: List[str] = [
    "https://www.google.com",
    "https://www.wikipedia.org",
    "https://www.github.com",
    "https://example.com"
]

# Filtri predefiniti per CDX
DEFAULT_STATUS_FILTERS: List[str] = ["200", "301", "302"]
DEFAULT_MIMETYPE_FILTERS: List[str] = ["text/html", "application/pdf"]

# Configurazione sicurezza
ALLOWED_DOMAINS: List[str] = []          # Lista vuota = tutti i domini permessi
BLOCKED_DOMAINS: List[str] = [           # Domini bloccati per sicurezza
    "localhost",
    "127.0.0.1",
    "0.0.0.0"
]

# Configurazione sviluppo
DEBUG_MODE: bool = False            # Modalità debug
SHOW_RAW_RESPONSES: bool = False    # Mostra risposte API raw
VERBOSE_LOGGING: bool = False       # Logging verboso

# Messaggi personalizzabili
MESSAGES: Dict[str, str] = {
    "welcome": "Benvenuto nel Wayback Machine API Tester! 🕰️",
    "api_error": "❌ Errore nell'API. Riprova più tardi.",
    "success": "✅ Operazione completata con successo!",
    "loading": "⏳ Elaborazione in corso...",
    "no_results": "📭 Nessun risultato trovato.",
    "rate_limit": "⚠️ Limite di rate raggiunto. Attendi prima di riprovare."
}

# Configurazione colori (per grafici Plotly)
COLOR_PALETTE: Dict[str, str] = {
    "primary": "#1f77b4",
    "success": "#2ca02c", 
    "warning": "#ff7f0e",
    "error": "#d62728",
    "info": "#17becf"
}

# Configurazione esportazione
EXPORT_SETTINGS: Dict[str, Any] = {
    "include_timestamp": True,
    "include_metadata": True,
    "compress_output": False,
    "max_export_rows": 10000
}