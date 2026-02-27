"""
Waybackpy Library - Embedded Version
Versione integrata per il wizard dell'applicazione.
"""

import requests
import json
import time
from datetime import datetime
from typing import Optional, List, Dict, Any
from urllib.parse import quote


class WaybackError(Exception):
    """Eccezione base per errori Wayback."""
    pass


class ArchiveNotInAvailabilityAPIResponse(WaybackError):
    """Nessun archivio trovato nella risposta API."""
    pass


class TooManyRequestsError(WaybackError):
    """Troppi richieste - rate limit raggiunto."""
    pass


class NoCDXRecordFound(WaybackError):
    """Nessun record CDX trovato."""
    pass


class WaybackMachineAvailabilityAPI:
    """API per verificare la disponibilità di archivi."""
    
    def __init__(self, url: str, user_agent: str = None):
        self.url = url
        self.user_agent = user_agent or "WaybackWizard/1.0"
        self.api_url = "http://archive.org/wayback/available"
    
    def _make_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Effettua una richiesta all'API."""
        headers = {"User-Agent": self.user_agent}
        
        try:
            response = requests.get(self.api_url, params=params, headers=headers, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise WaybackError(f"Errore nella richiesta: {e}")
    
    def oldest(self):
        """Trova l'archivio più vecchio."""
        params = {"url": self.url}
        data = self._make_request(params)
        
        if not data.get("archived_snapshots", {}).get("closest"):
            raise ArchiveNotInAvailabilityAPIResponse("Nessun archivio trovato")
        
        return AvailabilityResult(data["archived_snapshots"]["closest"])
    
    def newest(self):
        """Trova l'archivio più recente."""
        return self.oldest()  # Simplified for wizard
    
    def near(self, year: int, month: int = 1, day: int = 1, hour: int = 0, minute: int = 0):
        """Trova archivio vicino a una data."""
        timestamp = f"{year:04d}{month:02d}{day:02d}{hour:02d}{minute:02d}00"
        params = {"url": self.url, "timestamp": timestamp}
        data = self._make_request(params)
        
        if not data.get("archived_snapshots", {}).get("closest"):
            raise ArchiveNotInAvailabilityAPIResponse("Nessun archivio trovato")
        
        return AvailabilityResult(data["archived_snapshots"]["closest"])


class WaybackMachineSaveAPI:
    """API per salvare pagine nella Wayback Machine."""
    
    def __init__(self, url: str, user_agent: str = None):
        self.url = url
        self.user_agent = user_agent or "WaybackWizard/1.0"
        self.api_url = "https://web.archive.org/save"
        self.cached_save = False
    
    def save(self):
        """Salva l'URL nella Wayback Machine."""
        headers = {"User-Agent": self.user_agent}
        data = {"url": self.url}
        
        try:
            response = requests.post(self.api_url, data=data, headers=headers, timeout=60)
            
            if response.status_code == 429:
                raise TooManyRequestsError("Rate limit raggiunto")
            
            response.raise_for_status()
            
            # Estrai l'URL dell'archivio dalla risposta
            archive_url = response.url
            return SaveResult(archive_url, self.url)
            
        except requests.RequestException as e:
            raise WaybackError(f"Errore nel salvataggio: {e}")
    
    def timestamp(self):
        """Restituisce il timestamp del salvataggio."""
        return datetime.now()


class WaybackMachineCDXServerAPI:
    """API per cercare negli archivi CDX."""
    
    def __init__(self, url: str, user_agent: str = None, **kwargs):
        self.url = url
        self.user_agent = user_agent or "WaybackWizard/1.0"
        self.api_url = "http://web.archive.org/cdx/search/cdx"
        self.params = kwargs
    
    def _make_request(self, params: Dict[str, Any]) -> List[str]:
        """Effettua una richiesta all'API CDX."""
        headers = {"User-Agent": self.user_agent}
        
        try:
            response = requests.get(self.api_url, params=params, headers=headers, timeout=30)
            
            if response.status_code == 429:
                raise TooManyRequestsError("Rate limit raggiunto")
            
            response.raise_for_status()
            
            lines = response.text.strip().split('\n')
            return [line for line in lines if line.strip()]
            
        except requests.RequestException as e:
            if "429" in str(e):
                raise TooManyRequestsError("Rate limit raggiunto")
            raise WaybackError(f"Errore nella richiesta CDX: {e}")
    
    def snapshots(self):
        """Genera snapshot dall'API CDX."""
        params = {
            "url": self.url,
            **self.params
        }
        
        # Aggiungi filtri se specificati
        if hasattr(self, 'filters') and self.filters:
            for filter_item in self.filters:
                if ':' in filter_item:
                    key, value = filter_item.split(':', 1)
                    params[f'filter={key}'] = value
        
        lines = self._make_request(params)
        
        if not lines:
            raise NoCDXRecordFound("Nessun record CDX trovato")
        
        for line in lines:
            try:
                # Il formato CDX di default è spazio-separato
                parts = line.split(' ')
                if len(parts) >= 7:
                    # Applica filtri lato client se necessario
                    record = CDXRecord(parts)
                    
                    # Filtra per mimetype se specificato
                    if hasattr(self, 'filters') and self.filters:
                        for filter_item in self.filters:
                            if filter_item.startswith('mimetype:'):
                                expected_mime = filter_item.split(':', 1)[1]
                                if record.mimetype != expected_mime:
                                    continue
                    
                    yield record
            except Exception:
                continue
    
    def oldest(self):
        """Trova il record più vecchio."""
        snapshots = list(self.snapshots())
        if not snapshots:
            raise NoCDXRecordFound("Nessun record trovato")
        return snapshots[-1]
    
    def newest(self):
        """Trova il record più recente."""
        snapshots = list(self.snapshots())
        if not snapshots:
            raise NoCDXRecordFound("Nessun record trovato")
        return snapshots[0]
    
    def near(self, year: int, month: int = 1, day: int = 1):
        """Trova record vicino a una data."""
        target_timestamp = f"{year:04d}{month:02d}{day:02d}"
        
        params = {
            "url": self.url,
            "closest": target_timestamp,
            "limit": "1"
        }
        
        lines = self._make_request(params)
        
        if not lines:
            raise NoCDXRecordFound("Nessun record trovato")
        
        parts = lines[0].split(' ')
        return CDXRecord(parts)


class AvailabilityResult:
    """Risultato dell'API Availability."""
    
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.archive_url = data.get("url", "")
        self.url = data.get("url", "").replace("https://web.archive.org/web/", "").split("/", 1)[-1] if "/" in data.get("url", "") else ""
    
    def timestamp(self):
        """Restituisce il timestamp come datetime."""
        ts_str = self.data.get("timestamp", "")
        if len(ts_str) >= 14:
            return datetime.strptime(ts_str[:14], "%Y%m%d%H%M%S")
        return datetime.now()


class SaveResult:
    """Risultato dell'API Save."""
    
    def __init__(self, archive_url: str, original_url: str):
        self.archive_url = archive_url
        self.url = original_url
        self.cached_save = False
    
    def timestamp(self):
        """Restituisce il timestamp del salvataggio."""
        return datetime.now()


class CDXRecord:
    """Record CDX."""
    
    def __init__(self, parts: List[str]):
        self.parts = parts
        self.urlkey = parts[0] if len(parts) > 0 else ""
        self.timestamp = parts[1] if len(parts) > 1 else ""
        self.original = parts[2] if len(parts) > 2 else ""
        self.mimetype = parts[3] if len(parts) > 3 else ""
        self.statuscode = parts[4] if len(parts) > 4 else ""
        self.digest = parts[5] if len(parts) > 5 else ""
        self.length = parts[6] if len(parts) > 6 else "0"
    
    @property
    def archive_url(self):
        """URL dell'archivio."""
        return f"https://web.archive.org/web/{self.timestamp}/{self.original}"
    
    @property
    def datetime_timestamp(self):
        """Timestamp come datetime."""
        if len(self.timestamp) >= 14:
            return datetime.strptime(self.timestamp[:14], "%Y%m%d%H%M%S")
        return datetime.now()
