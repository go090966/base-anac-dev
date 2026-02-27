#!/usr/bin/env python3
"""
📄 PDF Archive Explorer - Configurazioni

Configurazioni e costanti per l'applicazione PDF Archive Explorer.
"""

# Configurazioni API
API_CONFIG = {
    'rate_limit': {
        'requests_per_minute': 12,  # Limite conservativo per Internet Archive
        'delay_seconds': 5,         # Ritardo tra richieste
        'max_retries': 3           # Tentativi massimi per errori temporanei
    },
    'search': {
        'max_results_per_pattern': 100,  # Risultati massimi per pattern di ricerca
        'default_max_results': 200,      # Risultati totali di default
        'timeout_seconds': 30            # Timeout per richieste API
    }
}

# Pattern di ricerca comuni
SEARCH_PATTERNS = {
    'subdomains': [
        'docs', 'files', 'download', 'downloads', 'media', 'static', 
        'assets', 'resources', 'publications', 'papers', 'research',
        'library', 'archive', 'repository', 'content'
    ],
    'paths': [
        '/documents/', '/files/', '/downloads/', '/media/', '/assets/',
        '/publications/', '/papers/', '/research/', '/library/', '/archive/'
    ]
}

# Configurazioni UI
UI_CONFIG = {
    'colors': {
        'primary': '#e74c3c',      # Rosso per PDF
        'secondary': '#3498db',     # Blu per link
        'success': '#27ae60',       # Verde per successo
        'warning': '#f39c12',       # Arancione per avvisi
        'error': '#e74c3c'         # Rosso per errori
    },
    'pagination': {
        'results_per_page': 50,     # PDF mostrati per pagina
        'max_display': 100          # Massimo PDF da mostrare in UI
    }
}

# Filtri e validazioni
VALIDATION_CONFIG = {
    'url': {
        'min_length': 3,
        'max_length': 500,
        'allowed_schemes': ['http', 'https'],
        'blocked_extensions': ['.exe', '.zip', '.rar', '.tar.gz']
    },
    'date': {
        'min_year': 1996,          # Primo anno Wayback Machine
        'max_year': 2024,          # Anno corrente
        'default_range_years': 5    # Range di default per ricerche
    },
    'file': {
        'min_size_bytes': 1024,     # 1KB minimo
        'max_size_mb': 100,         # 100MB massimo per PDF
        'valid_extensions': ['.pdf']
    }
}

# Messaggi e testi
MESSAGES = {
    'search': {
        'no_results': "⚠️ Nessun PDF trovato per i criteri specificati. Prova ad ampliare il periodo di ricerca o cambiare dominio.",
        'error': "❌ Errore durante la ricerca. Verifica la connessione e riprova.",
        'rate_limit': "⏳ Rate limit raggiunto. Attendi qualche secondo prima di riprovare.",
        'success': "✅ Ricerca completata con successo!"
    },
    'validation': {
        'invalid_url': "❌ URL non valido. Inserisci un dominio o URL completo.",
        'invalid_date': "❌ Periodo di date non valido. La data di inizio deve essere precedente a quella di fine.",
        'future_date': "❌ Non è possibile cercare nel futuro. Seleziona date passate."
    }
}

# Configurazioni export
EXPORT_CONFIG = {
    'csv': {
        'columns': [
            'filename', 'url', 'archive_url', 'timestamp', 
            'size_bytes', 'domain', 'year', 'month', 'status_code'
        ],
        'date_format': '%Y-%m-%d %H:%M:%S'
    },
    'json': {
        'indent': 2,
        'ensure_ascii': False
    }
}

# Configurazioni analytics
ANALYTICS_CONFIG = {
    'charts': {
        'max_categories': 10,       # Massimo categorie nei grafici
        'color_scheme': 'Reds',     # Schema colori per grafici
        'height': 400               # Altezza di default grafici
    },
    'timeline': {
        'min_points': 2,            # Punti minimi per timeline
        'aggregation': 'yearly'     # Aggregazione di default
    }
}

def get_user_agent() -> str:
    """Restituisce un User Agent appropriato per le richieste."""
    return "PDF-Archive-Explorer/2.0 (Educational Research Tool; +https://github.com/pdf-explorer)"

def validate_url(url: str) -> tuple[bool, str]:
    """Valida un URL per la ricerca."""
    if not url or len(url) < VALIDATION_CONFIG['url']['min_length']:
        return False, MESSAGES['validation']['invalid_url']
    
    if len(url) > VALIDATION_CONFIG['url']['max_length']:
        return False, "❌ URL troppo lungo"
    
    # Controlla estensioni bloccate
    for ext in VALIDATION_CONFIG['url']['blocked_extensions']:
        if url.lower().endswith(ext):
            return False, f"❌ Tipo di file non supportato: {ext}"
    
    return True, ""

def validate_date_range(start_date, end_date) -> tuple[bool, str]:
    """Valida un range di date."""
    if start_date > end_date:
        return False, MESSAGES['validation']['invalid_date']
    
    current_year = 2024  # Aggiorna annualmente
    if start_date.year > current_year or end_date.year > current_year:
        return False, MESSAGES['validation']['future_date']
    
    if start_date.year < VALIDATION_CONFIG['date']['min_year']:
        return False, f"❌ Anno troppo vecchio. Minimo: {VALIDATION_CONFIG['date']['min_year']}"
    
    return True, ""

def format_file_size(size_bytes: int) -> str:
    """Formatta la dimensione del file in modo leggibile."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"

def get_search_suggestions(domain: str) -> list[str]:
    """Genera suggerimenti di ricerca per un dominio."""
    suggestions = []
    
    # Aggiungi varianti del dominio
    if not domain.startswith('www.'):
        suggestions.append(f"www.{domain}")
    
    # Aggiungi sottodomini comuni
    for subdomain in SEARCH_PATTERNS['subdomains'][:5]:  # Top 5
        suggestions.append(f"{subdomain}.{domain}")
    
    return suggestions