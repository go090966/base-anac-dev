#!/usr/bin/env python3
"""
Response Formatter - Formattazione unificata delle risposte API
"""

from datetime import datetime
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class ResponseFormatter:
    """Formattatore per le risposte delle API Wayback Machine."""
    
    def __init__(self):
        self.version = "1.0.0"
    
    def format_response(self, operation: str, result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Formatta una risposta API in formato standardizzato.
        
        Args:
            operation: Tipo di operazione (availability, save, cdx, pdf_scan)
            result: Risultato grezzo dall'API handler
            
        Returns:
            Risposta formattata con struttura standardizzata
        """
        try:
            # Struttura base della risposta
            response = {
                'success': result.get('success', False),
                'operation': operation,
                'timestamp': datetime.now().isoformat(),
                'version': self.version,
                'execution_time': result.get('execution_time', 0)
            }
            
            # Aggiungi dati specifici per operazione
            if operation == 'availability':
                response.update(self._format_availability_response(result))
            elif operation == 'save':
                response.update(self._format_save_response(result))
            elif operation == 'cdx':
                response.update(self._format_cdx_response(result))
            elif operation == 'pdf_scan':
                response.update(self._format_pdf_scan_response(result))
            
            # Gestione errori
            if not result.get('success', False):
                response['error'] = {
                    'message': result.get('error', 'Errore sconosciuto'),
                    'code': self._get_error_code(result.get('error', '')),
                    'details': result.get('details', {})
                }
            
            return response
            
        except Exception as e:
            logger.error(f"Errore nella formattazione risposta: {str(e)}")
            return {
                'success': False,
                'operation': operation,
                'timestamp': datetime.now().isoformat(),
                'version': self.version,
                'error': {
                    'message': f'Errore di formattazione: {str(e)}',
                    'code': 'FORMATTING_ERROR'
                }
            }
    
    def _format_availability_response(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Formatta risposta per Availability API."""
        data = {
            'data': {
                'url': result.get('url'),
                'method': result.get('method'),
                'found': result.get('found', False)
            }
        }
        
        if result.get('found'):
            data['data']['archive'] = {
                'url': result.get('archive_url'),
                'timestamp': result.get('timestamp'),
                'original_url': result.get('original_url'),
                'formatted_date': self._format_timestamp(result.get('timestamp'))
            }
        else:
            data['data']['message'] = result.get('message', 'Nessun archivio trovato')
        
        return data
    
    def _format_save_response(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Formatta risposta per Save API."""
        data = {
            'data': {
                'url': result.get('url'),
                'saved': result.get('saved', False)
            }
        }
        
        if result.get('saved'):
            data['data']['archive'] = {
                'url': result.get('archive_url'),
                'timestamp': result.get('timestamp'),
                'cached_save': result.get('cached_save', False),
                'formatted_date': self._format_timestamp(result.get('timestamp'))
            }
        else:
            data['data']['message'] = result.get('message', 'Salvataggio non riuscito')
        
        return data
    
    def _format_cdx_response(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Formatta risposta per CDX API."""
        snapshots = result.get('snapshots', [])
        
        data = {
            'data': {
                'url': result.get('url'),
                'count': result.get('count', 0),
                'snapshots': self._format_snapshots(snapshots),
                'parameters': result.get('parameters', {}),
                'statistics': self._format_cdx_statistics(result.get('stats', {}))
            }
        }
        
        return data
    
    def _format_pdf_scan_response(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Formatta risposta per PDF Scan."""
        pdf_files = result.get('pdf_files', [])
        
        data = {
            'data': {
                'url': result.get('url'),
                'count': result.get('count', 0),
                'pdf_files': self._format_pdf_files(pdf_files)
            }
        }
        
        return data
    
    def _format_snapshots(self, snapshots: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Formatta lista di snapshot CDX."""
        formatted = []
        
        for snapshot in snapshots:
            formatted_snapshot = {
                'timestamp': snapshot.get('timestamp'),
                'url': snapshot.get('original'),
                'archive_url': snapshot.get('archive_url'),
                'mimetype': snapshot.get('mimetype'),
                'status_code': snapshot.get('statuscode'),
                'digest': snapshot.get('digest'),
                'size': snapshot.get('length'),
                'formatted_date': self._format_timestamp(snapshot.get('timestamp')),
                'size_human': self._format_file_size(snapshot.get('length'))
            }
            formatted.append(formatted_snapshot)
        
        return formatted
    
    def _format_pdf_files(self, pdf_files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Formatta lista di file PDF."""
        formatted = []
        
        for pdf in pdf_files:
            formatted_pdf = {
                'filename': pdf.get('filename'),
                'url': pdf.get('url'),
                'archive_url': pdf.get('archive_url'),
                'timestamp': pdf.get('timestamp'),
                'date': pdf.get('date'),
                'size': pdf.get('size'),
                'size_human': self._format_file_size(pdf.get('size'))
            }
            formatted.append(formatted_pdf)
        
        return formatted
    
    def _format_cdx_statistics(self, stats: Dict[str, Any]) -> Dict[str, Any]:
        """Formatta statistiche CDX."""
        if not stats:
            return {}
        
        formatted_stats = {
            'mime_types': stats.get('mime_types', {}),
            'status_codes': stats.get('status_codes', {}),
            'years_covered': stats.get('years_covered', []),
            'date_range': {}
        }
        
        # Formatta range di date
        date_range = stats.get('date_range', {})
        if date_range.get('first'):
            formatted_stats['date_range']['first'] = {
                'timestamp': date_range['first'],
                'formatted': self._format_timestamp(date_range['first'])
            }
        if date_range.get('last'):
            formatted_stats['date_range']['last'] = {
                'timestamp': date_range['last'],
                'formatted': self._format_timestamp(date_range['last'])
            }
        
        return formatted_stats
    
    def _format_timestamp(self, timestamp) -> Optional[str]:
        """Formatta un timestamp Wayback in data leggibile."""
        if not timestamp:
            return None
        
        # Se è già un oggetto datetime, formattalo direttamente
        if isinstance(timestamp, datetime):
            return timestamp.strftime('%Y-%m-%d %H:%M:%S')
        
        # Se è una stringa, prova a parsarla
        try:
            timestamp = str(timestamp)
            if len(timestamp) >= 14:
                dt = datetime.strptime(timestamp[:14], '%Y%m%d%H%M%S')
                return dt.strftime('%Y-%m-%d %H:%M:%S')
            elif len(timestamp) >= 8:
                dt = datetime.strptime(timestamp[:8], '%Y%m%d')
                return dt.strftime('%Y-%m-%d')
            else:
                return timestamp
        except (ValueError, TypeError):
            return str(timestamp)
    
    def _format_file_size(self, size: Any) -> Optional[str]:
        """Formatta una dimensione file in formato leggibile."""
        if not size or not isinstance(size, (int, str)):
            return None
        
        try:
            size_bytes = int(size)
            
            if size_bytes < 1024:
                return f"{size_bytes} B"
            elif size_bytes < 1024 * 1024:
                return f"{size_bytes / 1024:.1f} KB"
            elif size_bytes < 1024 * 1024 * 1024:
                return f"{size_bytes / (1024 * 1024):.1f} MB"
            else:
                return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"
        except (ValueError, TypeError):
            return str(size)
    
    def _get_error_code(self, error_message: str) -> str:
        """Determina il codice errore basato sul messaggio."""
        error_lower = error_message.lower()
        
        if 'timeout' in error_lower:
            return 'TIMEOUT_ERROR'
        elif 'rate limit' in error_lower or 'too many requests' in error_lower:
            return 'RATE_LIMIT_ERROR'
        elif 'connection' in error_lower:
            return 'CONNECTION_ERROR'
        elif 'not found' in error_lower or 'no snapshots' in error_lower:
            return 'NOT_FOUND'
        elif 'invalid' in error_lower or 'validation' in error_lower:
            return 'VALIDATION_ERROR'
        else:
            return 'UNKNOWN_ERROR'
    
    def format_error_response(self, operation: str, error_message: str, 
                            error_code: str = None, details: Dict[str, Any] = None) -> Dict[str, Any]:
        """Formatta una risposta di errore standardizzata."""
        return {
            'success': False,
            'operation': operation,
            'timestamp': datetime.now().isoformat(),
            'version': self.version,
            'error': {
                'message': error_message,
                'code': error_code or self._get_error_code(error_message),
                'details': details or {}
            }
        }
    
    def format_health_response(self, status: str = 'healthy') -> Dict[str, Any]:
        """Formatta risposta per health check."""
        return {
            'status': status,
            'timestamp': datetime.now().isoformat(),
            'version': self.version,
            'supported_operations': ['availability', 'save', 'cdx', 'pdf_scan'],
            'api_info': {
                'name': 'Wayback Machine API Handler',
                'description': 'API unificata per interagire con Internet Archive Wayback Machine',
                'documentation': '/api'
            }
        }