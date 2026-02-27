#!/usr/bin/env python3
"""
Backend API Handler - Gestisce tutte le operazioni Wayback Machine
"""

import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import sys
import os

# Aggiungi il percorso per waybackpy
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from waybackpy.availability_api import WaybackMachineAvailabilityAPI
    from waybackpy.save_api import WaybackMachineSaveAPI
    from waybackpy.cdx_api import WaybackMachineCDXServerAPI
    from waybackpy.exceptions import WaybackError
except ImportError as e:
    print(f"Errore nell'importazione di waybackpy: {e}")

logger = logging.getLogger(__name__)


class RateLimiter:
    """Rate limiter per rispettare i limiti di Internet Archive.
    
    Limiti ufficiali Wayback Machine:
    - 15 richieste/minuto per endpoint generico
    - 5 secondi di delay consigliato tra chiamate
    - Save API: max 1 richiesta ogni 15-20 secondi
    """
    
    def __init__(self, requests_per_minute: int = 12, delay_seconds: float = 5.0, save_delay: float = 20.0):
        import threading
        self.requests_per_minute = requests_per_minute
        self.delay_seconds = delay_seconds
        self.save_delay = save_delay
        self.request_times: List[float] = []
        self.last_request_time: float = 0
        self._lock = threading.Lock()
        self.total_waits = 0
        self.total_wait_time = 0.0
    
    def wait_if_needed(self, operation: str = 'generic') -> float:
        """Applica rate limiting. Restituisce i secondi di attesa effettuati."""
        with self._lock:
            now = time.time()
            waited = 0.0
            
            # Delay minimo tra richieste (più alto per save)
            min_delay = self.save_delay if operation == 'save' else self.delay_seconds
            elapsed = now - self.last_request_time
            if elapsed < min_delay and self.last_request_time > 0:
                wait_time = min_delay - elapsed
                logger.info(f"⏳ Rate limit: attesa {wait_time:.1f}s prima della richiesta {operation}")
                time.sleep(wait_time)
                waited += wait_time
                now = time.time()
            
            # Pulizia richieste vecchie (> 60s)
            self.request_times = [t for t in self.request_times if now - t < 60]
            
            # Controlla richieste/minuto
            if len(self.request_times) >= self.requests_per_minute:
                oldest = self.request_times[0]
                wait_time = 60 - (now - oldest) + 0.5
                if wait_time > 0:
                    logger.warning(f"🚦 Rate limit raggiunto ({self.requests_per_minute}/min). Attesa {wait_time:.1f}s")
                    time.sleep(wait_time)
                    waited += wait_time
                    now = time.time()
                    self.request_times = [t for t in self.request_times if now - t < 60]
            
            self.request_times.append(now)
            self.last_request_time = now
            
            if waited > 0:
                self.total_waits += 1
                self.total_wait_time += waited
            
            return waited
    
    def get_stats(self) -> Dict[str, Any]:
        """Statistiche del rate limiter."""
        return {
            'requests_last_minute': len([t for t in self.request_times if time.time() - t < 60]),
            'max_per_minute': self.requests_per_minute,
            'delay_seconds': self.delay_seconds,
            'save_delay': self.save_delay,
            'total_waits': self.total_waits,
            'total_wait_time': round(self.total_wait_time, 2)
        }


class WaybackAPIHandler:
    """Handler unificato per tutte le API Wayback Machine."""
    
    def __init__(self, user_agent: str = None):
        self.user_agent = user_agent or (
            "Mozilla/5.0 (compatible; WaybackAPIHandler/1.0; "
            "+https://github.com/wayback-api-handler)"
        )
        self.default_timeout = 30
        self.rate_limiter = RateLimiter(
            requests_per_minute=int(os.getenv('RATE_LIMIT_REQUESTS', 12)),
            delay_seconds=float(os.getenv('RATE_LIMIT_DELAY', 5.0)),
            save_delay=float(os.getenv('RATE_LIMIT_SAVE_DELAY', 20.0))
        )
        logger.info(f"🚦 Rate limiter attivo: {self.rate_limiter.requests_per_minute} req/min, "
                     f"{self.rate_limiter.delay_seconds}s delay, {self.rate_limiter.save_delay}s save delay")
        
    def handle_availability(self, url: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Gestisce le richieste per l'Availability API.
        
        Parametri supportati:
        - method: "oldest", "newest", "near"
        - date: per il metodo "near" (formato YYYY-MM-DD)
        - year, month, day: alternativi a date per "near"
        """
        try:
            start_time = time.time()
            
            # Estrazione parametri
            method = parameters.get('method', 'newest')
            target_date = parameters.get('date')
            year = parameters.get('year')
            month = parameters.get('month')
            day = parameters.get('day')
            
            # Inizializza API
            api = WaybackMachineAvailabilityAPI(url, user_agent=self.user_agent)
            
            # Rate limiting prima della chiamata
            rate_wait = self.rate_limiter.wait_if_needed('availability')
            
            # Esegui operazione basata sul metodo
            result = None
            if method == 'oldest':
                result = api.oldest()
            elif method == 'newest':
                result = api.newest()
            elif method == 'near':
                if target_date:
                    # Parse della data
                    date_obj = datetime.strptime(target_date, '%Y-%m-%d')
                    result = api.near(year=date_obj.year, month=date_obj.month, day=date_obj.day)
                elif year:
                    result = api.near(year=int(year), month=int(month) if month else None, day=int(day) if day else None)
                else:
                    raise ValueError("Per il metodo 'near' è necessario specificare 'date' o 'year'")
            else:
                raise ValueError(f"Metodo non supportato: {method}")
            
            execution_time = time.time() - start_time
            
            # Formatta risultato
            if result and hasattr(result, 'archive_url'):
                # timestamp() è un metodo in waybackpy, restituisce datetime
                try:
                    ts_obj = result.timestamp() if callable(getattr(result, 'timestamp', None)) else result.timestamp
                    ts = ts_obj.strftime('%Y%m%d%H%M%S') if hasattr(ts_obj, 'strftime') else str(ts_obj)
                except Exception:
                    ts = None
                return {
                    'success': True,
                    'method': method,
                    'url': url,
                    'archive_url': result.archive_url,
                    'timestamp': ts,
                    'original_url': result.url,
                    'execution_time': round(execution_time, 3),
                    'found': True
                }
            else:
                return {
                    'success': True,
                    'method': method,
                    'url': url,
                    'found': False,
                    'message': 'Nessun archivio trovato per questo URL',
                    'execution_time': round(execution_time, 3)
                }
                
        except Exception as e:
            logger.error(f"Errore in availability API: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'method': method,
                'url': url,
                'execution_time': round(time.time() - start_time, 3)
            }
    
    def handle_save(self, url: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Gestisce le richieste per la Save API.
        
        Parametri supportati:
        - capture_all: bool - cattura tutti gli elementi
        - capture_outlinks: bool - cattura link esterni
        - max_tries: int - numero massimo di tentativi
        """
        try:
            start_time = time.time()
            
            # Estrazione parametri
            capture_all = parameters.get('capture_all', True)
            capture_outlinks = parameters.get('capture_outlinks', False)
            max_tries = parameters.get('max_tries', 3)
            
            # Inizializza API
            api = WaybackMachineSaveAPI(url, user_agent=self.user_agent)
            
            # Rate limiting (delay più alto per Save API)
            rate_wait = self.rate_limiter.wait_if_needed('save')
            
            # Esegui salvataggio
            result = api.save()
            
            execution_time = time.time() - start_time
            
            # Formatta risultato
            if result and hasattr(result, 'archive_url'):
                # timestamp() è un metodo in waybackpy, restituisce datetime
                try:
                    ts_obj = result.timestamp() if callable(getattr(result, 'timestamp', None)) else result.timestamp
                    ts = ts_obj.strftime('%Y%m%d%H%M%S') if hasattr(ts_obj, 'strftime') else str(ts_obj)
                except Exception:
                    ts = None
                return {
                    'success': True,
                    'url': url,
                    'archive_url': result.archive_url if hasattr(result, 'archive_url') else None,
                    'timestamp': ts,
                    'cached_save': getattr(result, 'cached_save', False),
                    'execution_time': round(execution_time, 3),
                    'saved': True
                }
            else:
                return {
                    'success': False,
                    'url': url,
                    'saved': False,
                    'message': 'Salvataggio non riuscito',
                    'execution_time': round(execution_time, 3)
                }
                
        except Exception as e:
            logger.error(f"Errore in save API: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'url': url,
                'saved': False,
                'execution_time': round(time.time() - start_time, 3)
            }
    
    def handle_cdx(self, url: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Gestisce le richieste per la CDX API.
        Usa chiamate HTTP dirette all'endpoint CDX (più veloce di waybackpy).
        
        Parametri supportati:
        - start_date: data inizio (YYYY-MM-DD)
        - end_date: data fine (YYYY-MM-DD)
        - limit: numero massimo risultati
        - match_type: "exact", "prefix", "host", "domain"
        - filters: lista di filtri (es: ["statuscode:200"])
        - collapse: tipo di raggruppamento
        """
        try:
            start_time = time.time()
            import requests as req
            
            # Estrazione parametri
            start_date = parameters.get('start_date')
            end_date = parameters.get('end_date')
            limit = parameters.get('limit', 100)
            match_type = parameters.get('match_type', 'exact')
            filters = parameters.get('filters', [])
            collapse = parameters.get('collapse')
            
            # Costruisci parametri per l'API CDX diretta
            cdx_params = {
                'url': url,
                'output': 'json',
                'limit': str(limit),
                'matchType': match_type
            }
            
            if start_date:
                cdx_params['from'] = datetime.strptime(start_date, '%Y-%m-%d').strftime('%Y%m%d')
            if end_date:
                cdx_params['to'] = datetime.strptime(end_date, '%Y-%m-%d').strftime('%Y%m%d')
            if collapse:
                cdx_params['collapse'] = collapse
            
            # Aggiungi filtri
            if filters:
                for i, f in enumerate(filters):
                    cdx_params[f'filter{i}' if i > 0 else 'filter'] = f
            
            # Rate limiting prima della chiamata
            rate_wait = self.rate_limiter.wait_if_needed('cdx')
            
            # Chiamata HTTP diretta al CDX Server
            response = req.get(
                'https://web.archive.org/cdx/search/cdx',
                params=cdx_params,
                headers={'User-Agent': self.user_agent},
                timeout=self.default_timeout
            )
            response.raise_for_status()
            
            data = response.json()
            
            execution_time = time.time() - start_time
            
            # Prima riga è l'header dei campi
            formatted_snapshots = []
            if len(data) > 1:
                # header: ["urlkey","timestamp","original","mimetype","statuscode","digest","length"]
                for row in data[1:]:
                    if len(row) >= 7:
                        formatted_snapshots.append({
                            'timestamp': row[1],
                            'original': row[2],
                            'mimetype': row[3],
                            'statuscode': row[4],
                            'digest': row[5],
                            'length': row[6],
                            'archive_url': f"https://web.archive.org/web/{row[1]}/{row[2]}"
                        })
            
            # Statistiche
            stats = self._calculate_cdx_stats(formatted_snapshots)
            
            return {
                'success': True,
                'url': url,
                'snapshots': formatted_snapshots,
                'count': len(formatted_snapshots),
                'stats': stats,
                'parameters': {
                    'start_date': start_date,
                    'end_date': end_date,
                    'limit': limit,
                    'match_type': match_type,
                    'filters': filters,
                    'collapse': collapse
                },
                'execution_time': round(execution_time, 3)
            }
            
        except Exception as e:
            logger.error(f"Errore in CDX API: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'url': url,
                'snapshots': [],
                'count': 0,
                'execution_time': round(time.time() - start_time, 3)
            }
    
    def handle_pdf_scan(self, url: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Gestisce la scansione di file PDF negli archivi.
        
        Parametri supportati:
        - start_date: data inizio (YYYY-MM-DD)
        - end_date: data fine (YYYY-MM-DD)
        - limit: numero massimo risultati
        - scan_mode: "domain" (tutto il dominio) o "path" (solo sotto l'URL dato)
        """
        try:
            from urllib.parse import urlparse
            
            scan_mode = parameters.get('scan_mode', 'domain')
            
            # Usa CDX API con filtro per PDF
            pdf_parameters = parameters.copy()
            pdf_parameters['filters'] = ['mimetype:application/pdf']
            
            if scan_mode == 'domain':
                # Estrai il dominio e cerca PDF in tutto il sito
                parsed = urlparse(url)
                domain = parsed.netloc or parsed.path.split('/')[0]
                # Rimuovi www. per ricerca più ampia
                if domain.startswith('www.'):
                    domain = domain[4:]
                pdf_parameters['match_type'] = 'domain'
                search_url = domain
            else:
                # Cerca solo sotto il path specificato
                pdf_parameters['match_type'] = 'prefix'
                search_url = url.rstrip('/') + '/*' if not url.endswith('/*') else url
            
            result = self.handle_cdx(search_url, pdf_parameters)
            
            if result['success']:
                # Filtra e formatta i PDF
                pdf_files = []
                for snapshot in result['snapshots']:
                    if snapshot['mimetype'] == 'application/pdf':
                        pdf_files.append({
                            'filename': snapshot['original'].split('/')[-1],
                            'url': snapshot['original'],
                            'archive_url': snapshot['archive_url'],
                            'timestamp': snapshot['timestamp'],
                            'size': snapshot.get('length'),
                            'date': self._format_timestamp(snapshot['timestamp'])
                        })
                
                return {
                    'success': True,
                    'url': url,
                    'pdf_files': pdf_files,
                    'count': len(pdf_files),
                    'execution_time': result['execution_time']
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Errore in PDF scan: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'url': url,
                'pdf_files': [],
                'count': 0
            }
    
    def _calculate_cdx_stats(self, snapshots: List[Dict]) -> Dict[str, Any]:
        """Calcola statistiche sui snapshot CDX."""
        if not snapshots:
            return {}
        
        # Conteggi per tipo MIME
        mime_counts = {}
        status_counts = {}
        years = set()
        
        for snapshot in snapshots:
            # MIME types
            mime = snapshot.get('mimetype', 'unknown')
            mime_counts[mime] = mime_counts.get(mime, 0) + 1
            
            # Status codes
            status = snapshot.get('statuscode', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
            
            # Years
            timestamp = snapshot.get('timestamp', '')
            if len(timestamp) >= 4:
                years.add(timestamp[:4])
        
        return {
            'mime_types': mime_counts,
            'status_codes': status_counts,
            'years_covered': sorted(list(years)),
            'date_range': {
                'first': min(s['timestamp'] for s in snapshots) if snapshots else None,
                'last': max(s['timestamp'] for s in snapshots) if snapshots else None
            }
        }
    
    def _format_timestamp(self, timestamp: str) -> str:
        """Formatta un timestamp Wayback in data leggibile."""
        try:
            if len(timestamp) >= 14:
                dt = datetime.strptime(timestamp[:14], '%Y%m%d%H%M%S')
                return dt.strftime('%Y-%m-%d %H:%M:%S')
            elif len(timestamp) >= 8:
                dt = datetime.strptime(timestamp[:8], '%Y%m%d')
                return dt.strftime('%Y-%m-%d')
            else:
                return timestamp
        except:
            return timestamp