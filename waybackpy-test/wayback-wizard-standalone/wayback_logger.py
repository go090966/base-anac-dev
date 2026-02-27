#!/usr/bin/env python3
"""
Sistema di Logging e Gestione Errori per Wayback Machine API

Questo modulo fornisce:
- Logging strutturato per tutte le chiamate API
- Gestione centralizzata degli errori
- Metriche di performance
- Report di utilizzo
- Retry logic intelligente
"""

import logging
import json
import time
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from pathlib import Path
from functools import wraps
import traceback
import threading


class RateLimiter:
    """Gestore del rate limiting per le API Wayback Machine.
    
    Implementa un ritardo di 4 secondi tra le richieste per rispettare
    il limite di 15 richieste al minuto dell'Internet Archive.
    """
    
    def __init__(self, requests_per_minute: int = 15, delay_seconds: float = 4.0):
        self.requests_per_minute = requests_per_minute
        self.delay_seconds = delay_seconds
        self.last_request_time = 0.0
        self.request_count = 0
        self.window_start = time.time()
        self.lock = threading.Lock()
        
        # Log della configurazione
        print(f"🚦 RateLimiter inizializzato: {requests_per_minute} richieste/minuto, ritardo {delay_seconds}s")
    
    def wait_if_needed(self) -> float:
        """Attende se necessario per rispettare il rate limit.
        
        Returns:
            float: Tempo di attesa effettivo in secondi
        """
        with self.lock:
            current_time = time.time()
            
            # Reset del contatore se è passato un minuto
            if current_time - self.window_start >= 60:
                self.request_count = 0
                self.window_start = current_time
            
            # Calcola il tempo trascorso dall'ultima richiesta
            time_since_last = current_time - self.last_request_time
            
            # Se non è passato abbastanza tempo, attendi
            wait_time = 0.0
            if time_since_last < self.delay_seconds:
                wait_time = self.delay_seconds - time_since_last
                print(f"⏳ Rate limiting: attesa di {wait_time:.1f}s...")
                time.sleep(wait_time)
            
            # Aggiorna i contatori
            self.last_request_time = time.time()
            self.request_count += 1
            
            # Log del progresso
            print(f"📊 Richiesta {self.request_count}/{self.requests_per_minute} nella finestra corrente")
            
            return wait_time
    
    def get_stats(self) -> Dict[str, Any]:
        """Restituisce statistiche del rate limiter."""
        with self.lock:
            current_time = time.time()
            window_elapsed = current_time - self.window_start
            
            return {
                'requests_in_window': self.request_count,
                'max_requests_per_minute': self.requests_per_minute,
                'window_elapsed_seconds': window_elapsed,
                'delay_between_requests': self.delay_seconds,
                'last_request_time': self.last_request_time
            }


class WaybackAPILogger:
    """Logger specializzato per le API di Wayback Machine."""
    
    def __init__(self, log_dir: str = "logs", log_level: str = "INFO", enable_rate_limiting: bool = True):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Inizializza il rate limiter
        self.rate_limiter = RateLimiter() if enable_rate_limiting else None
        
        # Error handler (sarà configurato successivamente)
        self.error_handler: Optional['WaybackErrorHandler'] = None
        
        # Configurazione logging
        self.logger = logging.getLogger("wayback_api")
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Rimuovi handler esistenti
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # Handler per file
        log_file = self.log_dir / f"wayback_api_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Handler per console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, log_level.upper()))
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)8s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        
        # Metriche
        self.metrics: Dict[str, Any] = {
            'api_calls': 0,
            'successful_calls': 0,
            'failed_calls': 0,
            'total_response_time': 0.0,
            'total_wait_time': 0.0,
            'errors_by_type': {},
            'calls_by_api': {
                'availability': 0,
                'save': 0,
                'cdx': 0
            },
            'session_start': datetime.now()
        }
        
        # Contatore delle richieste dettagliato
        self.request_counter: Dict[str, Any] = {
            'requests_per_minute': [],  # Lista di timestamp delle richieste nell'ultimo minuto
            'requests_per_hour': [],    # Lista di timestamp delle richieste nell'ultima ora
            'daily_requests': 0,        # Contatore giornaliero
            'last_reset_date': datetime.now().date(),
            'peak_requests_per_minute': 0,
            'peak_requests_per_hour': 0
        }
        
        # File delle metriche
        self.metrics_file = self.log_dir / "metrics.json"
        self.load_metrics()
        
        self.logger.info("🚀 WaybackAPILogger inizializzato")
    
    def apply_rate_limit(self) -> float:
        """Applica il rate limiting prima di una chiamata API.
        
        Returns:
            float: Tempo di attesa in secondi
        """
        if self.rate_limiter:
            return self.rate_limiter.wait_if_needed()
        return 0.0
    
    def get_rate_limit_stats(self) -> Optional[Dict[str, Any]]:
        """Restituisce le statistiche del rate limiter."""
        if self.rate_limiter:
            return self.rate_limiter.get_stats()
        return None
    
    def _update_request_counter(self):
        """Aggiorna il contatore delle richieste con timestamp corrente."""
        now = datetime.now()
        current_date = now.date()
        
        # Reset contatore giornaliero se necessario
        if current_date != self.request_counter['last_reset_date']:
            self.request_counter['daily_requests'] = 0
            self.request_counter['last_reset_date'] = current_date
        
        # Aggiungi timestamp corrente
        timestamp = now.timestamp()
        
        # Aggiorna contatori per minuto e ora
        self.request_counter['requests_per_minute'].append(timestamp)
        self.request_counter['requests_per_hour'].append(timestamp)
        self.request_counter['daily_requests'] += 1
        
        # Rimuovi timestamp vecchi (oltre 1 minuto e 1 ora)
        minute_ago = timestamp - 60
        hour_ago = timestamp - 3600
        
        self.request_counter['requests_per_minute'] = [
            ts for ts in self.request_counter['requests_per_minute'] if ts > minute_ago
        ]
        self.request_counter['requests_per_hour'] = [
            ts for ts in self.request_counter['requests_per_hour'] if ts > hour_ago
        ]
        
        # Aggiorna picchi
        current_rpm = len(self.request_counter['requests_per_minute'])
        current_rph = len(self.request_counter['requests_per_hour'])
        
        if current_rpm > self.request_counter['peak_requests_per_minute']:
            self.request_counter['peak_requests_per_minute'] = current_rpm
        
        if current_rph > self.request_counter['peak_requests_per_hour']:
            self.request_counter['peak_requests_per_hour'] = current_rph
    
    def get_request_counter_stats(self) -> Dict[str, Any]:
        """Restituisce le statistiche del contatore delle richieste."""
        now = datetime.now()
        
        # Pulisci timestamp vecchi prima di restituire le statistiche
        timestamp = now.timestamp()
        minute_ago = timestamp - 60
        hour_ago = timestamp - 3600
        
        requests_per_minute = self.request_counter.get('requests_per_minute', [])
        requests_per_hour = self.request_counter.get('requests_per_hour', [])
        
        current_requests_per_minute = [
            ts for ts in requests_per_minute if isinstance(ts, (int, float)) and ts > minute_ago
        ]
        current_requests_per_hour = [
            ts for ts in requests_per_hour if isinstance(ts, (int, float)) and ts > hour_ago
        ]
        
        return {
            'requests_last_minute': len(current_requests_per_minute),
            'requests_last_hour': len(current_requests_per_hour),
            'daily_requests': self.request_counter['daily_requests'],
            'peak_requests_per_minute': self.request_counter['peak_requests_per_minute'],
            'peak_requests_per_hour': self.request_counter['peak_requests_per_hour'],
            'current_date': self.request_counter['last_reset_date'].isoformat() if hasattr(self.request_counter['last_reset_date'], 'isoformat') else str(self.request_counter['last_reset_date']),
            'session_duration_minutes': (now - self.metrics['session_start']).total_seconds() / 60
        }
    
    def load_metrics(self):
        """Carica le metriche esistenti."""
        if self.metrics_file.exists():
            try:
                with open(self.metrics_file, 'r', encoding='utf-8') as f:
                    saved_metrics = json.load(f)
                    # Mantieni solo le metriche cumulative
                    self.metrics['api_calls'] = saved_metrics.get('api_calls', 0)
                    self.metrics['successful_calls'] = saved_metrics.get('successful_calls', 0)
                    self.metrics['failed_calls'] = saved_metrics.get('failed_calls', 0)
                    self.metrics['errors_by_type'] = saved_metrics.get('errors_by_type', {})
                    self.metrics['calls_by_api'] = saved_metrics.get('calls_by_api', {
                        'availability': 0, 'save': 0, 'cdx': 0
                    })
            except Exception as e:
                self.logger.warning(f"Impossibile caricare metriche: {e}")
    
    def save_metrics(self):
        """Salva le metriche su file."""
        try:
            # Prepara i dati per la serializzazione JSON
            metrics_to_save = self.metrics.copy()
            metrics_to_save['session_start'] = self.metrics['session_start'].isoformat()
            
            with open(self.metrics_file, 'w', encoding='utf-8') as f:
                json.dump(metrics_to_save, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Errore nel salvataggio metriche: {e}")
    
    def log_api_call(self, api_type: str, method: str, url: str, 
                     params: Optional[Dict[str, Any]] = None, success: bool = True, 
                     response_time: float = 0.0, error: Optional[Exception] = None,
                     result_data: Optional[Dict[str, Any]] = None, apply_rate_limit: bool = True):
        """Registra una chiamata API."""
        
        # Applica rate limiting se abilitato
        wait_time = 0.0
        if apply_rate_limit and self.rate_limiter:
            wait_time = self.rate_limiter.wait_if_needed()
        
        # Aggiorna contatore delle richieste
        self._update_request_counter()
        
        # Aggiorna metriche
        self.metrics['api_calls'] = self.metrics.get('api_calls', 0) + 1
        calls_by_api = self.metrics.setdefault('calls_by_api', {'availability': 0, 'save': 0, 'cdx': 0})
        calls_by_api[api_type] = calls_by_api.get(api_type, 0) + 1
        self.metrics['total_response_time'] = self.metrics.get('total_response_time', 0.0) + response_time
        self.metrics['total_wait_time'] = self.metrics.get('total_wait_time', 0.0) + wait_time
        
        if success:
            self.metrics['successful_calls'] = self.metrics.get('successful_calls', 0) + 1
        else:
            self.metrics['failed_calls'] = self.metrics.get('failed_calls', 0) + 1
            error_type = type(error).__name__ if error else 'UnknownError'
            errors_by_type = self.metrics.setdefault('errors_by_type', {})
            errors_by_type[error_type] = errors_by_type.get(error_type, 0) + 1
        
        # Prepara i dati del log
        log_data = {
            'api_type': api_type,
            'method': method,
            'url': url,
            'params': params or {},
            'success': success,
            'response_time_ms': round(response_time * 1000, 2),
            'timestamp': datetime.now().isoformat()
        }
        
        if result_data:
            log_data['result'] = result_data
        
        if error:
            log_data['error'] = {
                'type': type(error).__name__,
                'message': str(error),
                'traceback': traceback.format_exc() if self.logger.level <= logging.DEBUG else None
            }
        
        # Log del messaggio
        status = "✅" if success else "❌"
        message = f"{status} {api_type.upper()} | {method} | {url} | {response_time*1000:.0f}ms"
        
        if success:
            self.logger.info(message)
            if self.logger.level <= logging.DEBUG:
                self.logger.debug(f"Dettagli: {json.dumps(log_data, ensure_ascii=False, indent=2)}")
        else:
            self.logger.error(f"{message} | Errore: {error}")
            if self.logger.level <= logging.DEBUG:
                self.logger.debug(f"Dettagli errore: {json.dumps(log_data, ensure_ascii=False, indent=2)}")
        
        # Salva metriche periodicamente
        if self.metrics['api_calls'] % 10 == 0:
            self.save_metrics()
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Restituisce un riepilogo delle metriche."""
        total_calls = self.metrics.get('api_calls', 0)
        if total_calls == 0:
            return {'message': 'Nessuna chiamata API registrata'}
        
        total_response_time = self.metrics.get('total_response_time', 0.0)
        successful_calls = self.metrics.get('successful_calls', 0)
        failed_calls = self.metrics.get('failed_calls', 0)
        session_start = self.metrics.get('session_start', datetime.now())
        
        avg_response_time = total_response_time / total_calls
        success_rate = (successful_calls / total_calls) * 100
        
        session_duration = datetime.now() - session_start
        
        return {
            'session_duration': str(session_duration).split('.')[0],
            'total_api_calls': total_calls,
            'successful_calls': successful_calls,
            'failed_calls': failed_calls,
            'success_rate': round(success_rate, 2),
            'average_response_time_ms': round(avg_response_time * 1000, 2),
            'total_wait_time': self.metrics.get('total_wait_time', 0.0),
            'calls_by_api': self.metrics.get('calls_by_api', {}),
            'errors_by_type': self.metrics.get('errors_by_type', {}),
            'rate_limit_stats': self.get_rate_limit_stats()
        }
    
    def print_metrics_report(self):
        """Stampa un report dettagliato delle metriche."""
        summary = self.get_metrics_summary()
        
        if 'message' in summary:
            print(f"\n📊 {summary['message']}")
            return
        
        print("\n" + "="*60)
        print("📊 REPORT METRICHE WAYBACK API")
        print("="*60)
        
        print(f"\n⏱️  Durata sessione: {summary['session_duration']}")
        print(f"📞 Chiamate API totali: {summary['total_api_calls']}")
        print(f"✅ Chiamate riuscite: {summary['successful_calls']}")
        print(f"❌ Chiamate fallite: {summary['failed_calls']}")
        print(f"📈 Tasso di successo: {summary['success_rate']}%")
        print(f"⚡ Tempo medio risposta: {summary['average_response_time_ms']}ms")
        print(f"⏳ Tempo totale attesa rate limiting: {summary['total_wait_time']:.1f}s")
        
        # Rate limiting stats
        if summary['rate_limit_stats']:
            rl_stats = summary['rate_limit_stats']
            print(f"\n🚦 STATISTICHE RATE LIMITING:")
            print(f"   Richieste nella finestra corrente: {rl_stats['requests_in_window']}/{rl_stats['max_requests_per_minute']}")
            print(f"   Ritardo tra richieste: {rl_stats['delay_between_requests']}s")
            print(f"   Tempo trascorso nella finestra: {rl_stats['window_elapsed_seconds']:.1f}s")
        
        print("\n📋 CHIAMATE PER API:")
        for api, count in summary['calls_by_api'].items():
            percentage = (count / summary['total_api_calls']) * 100 if summary['total_api_calls'] > 0 else 0
            print(f"   {api.capitalize():<12}: {count:>3} ({percentage:>5.1f}%)")
        
        if summary['errors_by_type']:
            print("\n🚨 ERRORI PER TIPO:")
            for error_type, count in summary['errors_by_type'].items():
                print(f"   {error_type:<25}: {count:>3}")
        
        print("="*60)


class WaybackErrorHandler:
    """Gestore centralizzato degli errori per le API Wayback."""
    
    def __init__(self, logger: WaybackAPILogger, max_retries: int = 3, 
                 base_delay: float = 1.0, max_delay: float = 60.0, backoff_factor: float = 2.0):
        self.logger = logger
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.backoff_factor = backoff_factor
    
    def with_retry(self, api_type: str, method_name: str):
        """Decorator per aggiungere retry logic e logging con rate limiting."""
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                url = getattr(args[0], 'url', 'unknown') if args else 'unknown'
                
                for attempt in range(self.max_retries + 1):
                    # Applica rate limiting prima della chiamata API
                    wait_time = self.logger.apply_rate_limit()
                    
                    start_time = time.time()
                    
                    try:
                        result = func(*args, **kwargs)
                        response_time = time.time() - start_time
                        
                        # Log successo (senza applicare nuovamente il rate limiting)
                        result_data = self._extract_result_data(result)
                        self.logger.log_api_call(
                            api_type=api_type,
                            method=method_name,
                            url=url,
                            params=kwargs,
                            success=True,
                            response_time=response_time,
                            result_data=result_data,
                            apply_rate_limit=False  # Già applicato sopra
                        )
                        
                        return result
                    
                    except Exception as e:
                        response_time = time.time() - start_time
                        
                        # Determina se fare retry
                        should_retry = (
                            attempt < self.max_retries and 
                            self._should_retry_error(e)
                        )
                        
                        if should_retry:
                            delay = self._calculate_backoff_delay(attempt, e)
                            self.logger.logger.warning(
                                f"🔄 Tentativo {attempt + 1}/{self.max_retries + 1} fallito per {method_name}. "
                                f"Retry tra {delay:.1f}s. Errore: {e}"
                            )
                            time.sleep(delay)
                            continue
                        else:
                            # Log errore finale (senza applicare nuovamente il rate limiting)
                            self.logger.log_api_call(
                                api_type=api_type,
                                method=method_name,
                                url=url,
                                params=kwargs,
                                success=False,
                                response_time=response_time,
                                error=e,
                                apply_rate_limit=False  # Già applicato sopra
                            )
                            
                            # Re-raise l'eccezione
                            raise e
                
                # Non dovrebbe mai arrivare qui
                raise RuntimeError("Retry logic error")
            
            return wrapper
        return decorator
    
    def _calculate_backoff_delay(self, attempt: int, error: Exception) -> float:
        """Calcola il ritardo per il backoff esponenziale."""
        # Per errori 429 (Too Many Requests), usa un backoff più aggressivo
        try:
            from waybackpy.exceptions import TooManyRequestsError
            if isinstance(error, TooManyRequestsError):
                # Backoff più aggressivo per rate limiting
                delay = self.base_delay * (3.0 ** attempt)  # Fattore 3x invece di 2x
                return min(delay, self.max_delay)
        except ImportError:
            pass
        
        # Fallback per quando waybackpy non è disponibile
        error_str = str(error).lower()
        if '429' in str(error) or 'too many requests' in error_str:
            delay = self.base_delay * (3.0 ** attempt)
            return min(delay, self.max_delay)
        
        # Backoff standard per altri errori
        delay = self.base_delay * (self.backoff_factor ** attempt)
        return min(delay, self.max_delay)
    
    def _should_retry_error(self, error: Exception) -> bool:
        """Determina se un errore dovrebbe essere ritentato."""
        # Importa le eccezioni waybackpy se disponibili
        try:
            from waybackpy.exceptions import (
                TooManyRequestsError,
                WaybackError
            )
            
            # Retry per rate limiting
            if isinstance(error, TooManyRequestsError):
                return True
            
            # Retry per errori di rete generici
            if "timeout" in str(error).lower():
                return True
            
            if "connection" in str(error).lower():
                return True
            
        except ImportError:
            # Se waybackpy non è disponibile, usa logica generica
            error_str = str(error).lower()
            retry_keywords = ['timeout', 'connection', 'network', 'temporary', '429', '502', '503', '504']
            return any(keyword in error_str for keyword in retry_keywords)
        
        return False
    
    def _extract_result_data(self, result) -> Dict[str, Any]:
        """Estrae dati utili dal risultato per il logging."""
        if result is None:
            return {}
        
        data = {}
        
        # Per oggetti waybackpy
        if hasattr(result, 'archive_url'):
            data['archive_url'] = result.archive_url
        
        if hasattr(result, 'timestamp'):
            try:
                data['timestamp'] = result.timestamp().isoformat()
            except:
                data['timestamp'] = str(result.timestamp())
        
        if hasattr(result, 'url'):
            data['url'] = result.url
        
        if hasattr(result, 'statuscode'):
            data['status_code'] = result.statuscode
        
        if hasattr(result, 'cached_save'):
            data['cached_save'] = result.cached_save
        
        # Per liste/iteratori
        if hasattr(result, '__iter__') and not isinstance(result, str):
            try:
                items = list(result)
                data['count'] = len(items)
                if items and hasattr(items[0], 'datetime_timestamp'):
                    data['date_range'] = {
                        'oldest': items[-1].datetime_timestamp.isoformat(),
                        'newest': items[0].datetime_timestamp.isoformat()
                    }
            except:
                data['iterable'] = True
        
        return data


# Istanza globale del logger
_global_logger = None


def get_logger(log_dir: str = "logs", log_level: str = "INFO", enable_rate_limiting: bool = True) -> WaybackAPILogger:
    """Ottiene un'istanza globale del logger con rate limiting opzionale."""
    global _global_logger
    if _global_logger is None:
        _global_logger = WaybackAPILogger(log_dir, log_level, enable_rate_limiting)
    return _global_logger

def get_rate_limited_logger(log_dir: str = "logs", log_level: str = "INFO", 
                           requests_per_minute: int = 15, delay_seconds: float = 4.0,
                           max_retries: int = 3, base_delay: float = 1.0, 
                           max_delay: float = 60.0, backoff_factor: float = 2.0) -> WaybackAPILogger:
    """Ottiene un logger con rate limiting e backoff esponenziale personalizzato."""
    logger = WaybackAPILogger(log_dir, log_level, enable_rate_limiting=True)
    if logger.rate_limiter:
        logger.rate_limiter.requests_per_minute = requests_per_minute
        logger.rate_limiter.delay_seconds = delay_seconds
        print(f"🔧 Rate limiter configurato: {requests_per_minute} richieste/minuto, ritardo {delay_seconds}s")
    
    # Configura error handler con backoff esponenziale
    logger.error_handler = WaybackErrorHandler(
        logger,
        max_retries=max_retries,
        base_delay=base_delay,
        max_delay=max_delay,
        backoff_factor=backoff_factor
    )
    print(f"🔧 Error handler configurato: max_retries={max_retries}, base_delay={base_delay}s, max_delay={max_delay}s, backoff_factor={backoff_factor}")
    
    return logger


def get_error_handler(max_retries: int = 3) -> WaybackErrorHandler:
    """Ottiene un gestore errori con il logger globale."""
    logger = get_logger()
    return WaybackErrorHandler(logger, max_retries)


# Funzioni di utilità
def log_session_summary():
    """Stampa un riepilogo della sessione corrente."""
    logger = get_logger()
    logger.print_metrics_report()
    logger.save_metrics()


def clear_old_logs(days_to_keep: int = 7):
    """Rimuove i log più vecchi di N giorni."""
    logger = get_logger()
    log_dir = logger.log_dir
    
    cutoff_date = datetime.now() - timedelta(days=days_to_keep)
    removed_count = 0
    
    for log_file in log_dir.glob("wayback_api_*.log"):
        try:
            # Estrai la data dal nome del file
            date_str = log_file.stem.split('_')[-1]
            file_date = datetime.strptime(date_str, '%Y%m%d')
            
            if file_date < cutoff_date:
                log_file.unlink()
                removed_count += 1
                logger.logger.info(f"🗑️  Rimosso log vecchio: {log_file.name}")
        
        except (ValueError, IndexError) as e:
            logger.logger.warning(f"Impossibile processare file log {log_file.name}: {e}")
    
    if removed_count > 0:
        logger.logger.info(f"🧹 Pulizia completata: {removed_count} file rimossi")
    else:
        logger.logger.info("🧹 Nessun file da rimuovere")


if __name__ == "__main__":
    # Test del sistema con rate limiting
    print("🧪 Test del sistema di logging Wayback API con Rate Limiting")
    
    # Test con rate limiting abilitato
    logger = get_rate_limited_logger(log_level="DEBUG", requests_per_minute=15, delay_seconds=4.0)
    error_handler = get_error_handler()
    
    print("\n🔄 Simulazione di chiamate API con rate limiting...")
    
    # Simula alcune chiamate API per testare il rate limiting
    test_urls = [
        "https://example.com",
        "https://google.com", 
        "https://github.com"
    ]
    
    for i, url in enumerate(test_urls, 1):
        print(f"\n--- Chiamata API {i}/{len(test_urls)} ---")
        
        # Simula chiamata availability
        logger.log_api_call(
            api_type="availability",
            method="oldest",
            url=url,
            success=True,
            response_time=0.5,
            result_data={'archive_url': f'https://web.archive.org/web/20200101000000/{url}'}
        )
        
        # Simula chiamata CDX
        logger.log_api_call(
            api_type="cdx",
            method="search",
            url=url,
            success=True,
            response_time=1.2,
            result_data={'results_count': 10}
        )
    
    # Simula un errore
    logger.log_api_call(
        api_type="save",
        method="save",
        url="https://example.com",
        success=False,
        response_time=2.1,
        error=Exception("Rate limit exceeded")
    )
    
    print("\n📊 Report finale:")
    logger.print_metrics_report()
    log_session_summary()