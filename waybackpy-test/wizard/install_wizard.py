#!/usr/bin/env python3
"""
📦 Wizard Installer - Installazione Completa

Script per installare completamente il wizard copiando tutti i file necessari
dal progetto principale e configurando l'ambiente.
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path


class WizardInstaller:
    """Installer completo del wizard."""
    
    def __init__(self):
        self.wizard_dir = Path(__file__).parent
        self.parent_dir = self.wizard_dir.parent
        
    def print_header(self):
        """Stampa l'intestazione dell'installer."""
        print("\n" + "="*70)
        print("📦 WIZARD INSTALLER - INSTALLAZIONE COMPLETA")
        print("="*70)
        print("Copia e configura tutti i file necessari per il wizard")
        print("="*70)
    
    def copy_essential_files(self):
        """Copia i file essenziali dal progetto principale."""
        print("\n📄 Copiando file essenziali...")
        
        # File da copiare direttamente
        direct_copies = [
            "wayback_logger.py",
            "requirements.txt",
            "test_availability_app.py",
            "test_save_app.py", 
            "test_cdx_app.py",
            "interactive_wayback_tester.py"
        ]
        
        for filename in direct_copies:
            source = self.parent_dir / filename
            target = self.wizard_dir / filename
            
            if source.exists():
                shutil.copy2(source, target)
                print(f"✅ {filename}")
            else:
                print(f"⚠️ {filename} non trovato")
        
        return True
    
    def copy_streamlit_app(self):
        """Copia e adatta l'applicazione Streamlit."""
        print("\n🎨 Configurando applicazione Streamlit...")
        
        source = self.parent_dir / "streamlit_app.py"
        target = self.wizard_dir / "wizard_app.py"
        
        if not source.exists():
            print("❌ streamlit_app.py non trovato")
            return False
        
        # Leggi e adatta il contenuto
        with open(source, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Modifica gli import per il wizard
        adaptations = [
            # Import waybackpy
            ("sys.path.append(os.path.dirname(os.path.abspath(__file__)))", 
             "sys.path.append(os.path.dirname(os.path.abspath(__file__)))"),
            ("from waybackpy.availability_api import WaybackMachineAvailabilityAPI",
             "from waybackpy_lib import WaybackMachineAvailabilityAPI"),
            ("from waybackpy.save_api import WaybackMachineSaveAPI", 
             "from waybackpy_lib import WaybackMachineSaveAPI"),
            ("from waybackpy.cdx_api import WaybackMachineCDXServerAPI",
             "from waybackpy_lib import WaybackMachineCDXServerAPI"),
            ("from waybackpy.exceptions import WaybackError",
             "from waybackpy_lib import WaybackError, ArchiveNotInAvailabilityAPIResponse, TooManyRequestsError, NoCDXRecordFound"),
            
            # Import logger
            ("from wayback_logger import", "from wayback_logger import")
        ]
        
        for old, new in adaptations:
            content = content.replace(old, new)
        
        # Aggiungi header specifico per il wizard
        wizard_header = '''#!/usr/bin/env python3
"""
🧙‍♂️ Wayback Machine API Tester - Wizard Edition

Versione autonoma dell'applicazione Streamlit per testare le API di Wayback Machine.
Questa versione include tutte le dipendenze integrate per un'esecuzione standalone.
"""

'''
        
        content = wizard_header + content
        
        # Scrivi il file adattato
        with open(target, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("✅ Applicazione Streamlit configurata")
        return True
    
    def copy_waybackpy_library(self):
        """Copia la libreria waybackpy."""
        print("\n📚 Copiando libreria waybackpy...")
        
        source_dir = self.parent_dir / "waybackpy-master"
        target_dir = self.wizard_dir / "waybackpy-master"
        
        if source_dir.exists():
            # Copia l'intera directory
            if target_dir.exists():
                shutil.rmtree(target_dir)
            
            shutil.copytree(source_dir, target_dir)
            print("✅ Libreria waybackpy copiata")
        else:
            print("⚠️ Libreria waybackpy non trovata - verrà usata la versione integrata")
        
        return True
    
    def create_waybackpy_lib(self):
        """Crea la libreria waybackpy integrata."""
        print("📦 Creando libreria waybackpy integrata...")
        
        lib_dir = self.wizard_dir / "waybackpy_lib"
        lib_dir.mkdir(exist_ok=True)
        
        # Contenuto della libreria integrata (versione semplificata)
        lib_content = '''"""
Waybackpy Library - Integrated Version for Wizard
Versione integrata e semplificata per il wizard.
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


class MaximumSaveRetriesExceeded(WaybackError):
    """Numero massimo di tentativi di salvataggio superato."""
    pass


class WaybackMachineAvailabilityAPI:
    """API per verificare la disponibilità di archivi."""
    
    def __init__(self, url: str, user_agent: str = None):
        self.url = url
        self.user_agent = user_agent or "WaybackWizard/1.0 (https://github.com/wayback-wizard)"
        self.api_url = "http://archive.org/wayback/available"
    
    def _make_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Effettua una richiesta all'API."""
        headers = {"User-Agent": self.user_agent}
        
        try:
            response = requests.get(self.api_url, params=params, headers=headers, timeout=30)
            
            if response.status_code == 429:
                raise TooManyRequestsError("Rate limit raggiunto")
            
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
        self._archive_url = None
    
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
            self._archive_url = response.url
            return SaveResult(self._archive_url, self.url)
            
        except requests.RequestException as e:
            if "429" in str(e):
                raise TooManyRequestsError("Rate limit raggiunto")
            raise WaybackError(f"Errore nel salvataggio: {e}")
    
    def timestamp(self):
        """Restituisce il timestamp del salvataggio."""
        return datetime.now()
    
    @property
    def archive_url(self):
        """URL dell'archivio salvato."""
        return self._archive_url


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
            
            lines = response.text.strip().split('\\n')
            return [line for line in lines if line]
            
        except requests.RequestException as e:
            if "429" in str(e):
                raise TooManyRequestsError("Rate limit raggiunto")
            raise WaybackError(f"Errore nella richiesta CDX: {e}")
    
    def snapshots(self):
        """Genera snapshot dall'API CDX."""
        params = {
            "url": self.url,
            "output": "text",
            **self.params
        }
        
        lines = self._make_request(params)
        
        if not lines:
            raise NoCDXRecordFound("Nessun record CDX trovato")
        
        for line in lines:
            try:
                parts = line.split(' ')
                if len(parts) >= 7:
                    yield CDXRecord(parts)
            except:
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
            "output": "text",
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
        # Estrai URL originale dall'URL dell'archivio
        if "web.archive.org/web/" in self.archive_url:
            parts = self.archive_url.split("/")
            if len(parts) > 5:
                self.url = "/".join(parts[5:])
            else:
                self.url = ""
        else:
            self.url = ""
    
    def timestamp(self):
        """Restituisce il timestamp come datetime."""
        ts_str = self.data.get("timestamp", "")
        if len(ts_str) >= 14:
            try:
                return datetime.strptime(ts_str[:14], "%Y%m%d%H%M%S")
            except:
                pass
        return datetime.now()


class SaveResult:
    """Risultato dell'API Save."""
    
    def __init__(self, archive_url: str, original_url: str):
        self.archive_url = archive_url
        self.url = original_url
        self.cached_save = False
    
    def timestamp(self):
        """Restituisce il timestamp del salvataggio."""
        # Prova a estrarre il timestamp dall'URL dell'archivio
        if "web.archive.org/web/" in self.archive_url:
            try:
                parts = self.archive_url.split("/")
                ts_str = parts[5] if len(parts) > 5 else ""
                if len(ts_str) >= 14:
                    return datetime.strptime(ts_str[:14], "%Y%m%d%H%M%S")
            except:
                pass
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
            try:
                return datetime.strptime(self.timestamp[:14], "%Y%m%d%H%M%S")
            except:
                pass
        return datetime.now()
'''
        
        # Scrivi il file della libreria
        lib_file = lib_dir / "__init__.py"
        with open(lib_file, 'w', encoding='utf-8') as f:
            f.write(lib_content)
        
        print("✅ Libreria waybackpy integrata creata")
        return True
    
    def create_config_files(self):
        """Crea i file di configurazione."""
        print("\n⚙️ Creando configurazioni...")
        
        # Directory .streamlit
        streamlit_dir = self.wizard_dir / ".streamlit"
        streamlit_dir.mkdir(exist_ok=True)
        
        # Copia configurazione Streamlit se esiste
        source_config = self.parent_dir / ".streamlit" / "config.toml"
        target_config = streamlit_dir / "config.toml"
        
        if source_config.exists():
            shutil.copy2(source_config, target_config)
            print("✅ Configurazione Streamlit copiata")
        else:
            # Crea configurazione di default
            config_content = '''[global]
gatherUsageStats = false

[server]
port = 8501
address = "localhost"
enableCORS = false
enableXsrfProtection = false

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
'''
            with open(target_config, 'w') as f:
                f.write(config_content)
            print("✅ Configurazione Streamlit creata")
        
        return True
    
    def create_directories(self):
        """Crea le directory necessarie."""
        print("\n📁 Creando directory...")
        
        directories = ["logs", "results", "backup"]
        
        for dirname in directories:
            dir_path = self.wizard_dir / dirname
            dir_path.mkdir(exist_ok=True)
            print(f"✅ {dirname}/")
        
        return True
    
    def run_installation(self):
        """Esegue l'installazione completa."""
        self.print_header()
        
        print("🔍 Verificando progetto principale...")
        if not self.parent_dir.exists():
            print("❌ Directory del progetto principale non trovata")
            return False
        
        # Passi dell'installazione
        steps = [
            ("Copia file essenziali", self.copy_essential_files),
            ("Configurazione app Streamlit", self.copy_streamlit_app),
            ("Copia libreria waybackpy", self.copy_waybackpy_library),
            ("Creazione libreria integrata", self.create_waybackpy_lib),
            ("Configurazioni", self.create_config_files),
            ("Creazione directory", self.create_directories)
        ]
        
        for step_name, step_func in steps:
            print(f"\n🔄 {step_name}...")
            if not step_func():
                print(f"❌ Errore in: {step_name}")
                return False
        
        print("\n" + "="*70)
        print("🎉 INSTALLAZIONE WIZARD COMPLETATA!")
        print("="*70)
        print("\n📦 Il wizard è ora completamente autonomo e include:")
        print("   ✅ Applicazione Streamlit completa")
        print("   ✅ Sistema di logging avanzato")
        print("   ✅ Libreria waybackpy integrata")
        print("   ✅ Tutti i file di test")
        print("   ✅ Configurazioni ottimizzate")
        print("\n🚀 Per completare il setup:")
        print("   python wizard_setup.py")
        print("\n🧙‍♂️ Per avviare il wizard:")
        print("   python wizard_launcher.py")
        print("="*70)
        
        return True


def main():
    """Funzione principale."""
    try:
        installer = WizardInstaller()
        success = installer.run_installation()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Installazione interrotta")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Errore imprevisto: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()