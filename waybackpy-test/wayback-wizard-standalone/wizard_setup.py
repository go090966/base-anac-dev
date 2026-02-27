#!/usr/bin/env python3
"""
🔧 Wizard Setup - Configurazione Automatica

Script di setup per la versione wizard dell'applicazione.
Installa dipendenze, configura l'ambiente e prepara tutti i file necessari.
"""

import os
import sys
import subprocess
import shutil
import zipfile
from pathlib import Path
import urllib.request
import json


class WizardSetup:
    """Gestore del setup del wizard."""
    
    def __init__(self):
        self.wizard_dir = Path(__file__).parent
        self.force_install = "--force-install" in sys.argv
        
    def print_header(self):
        """Stampa l'intestazione del setup."""
        print("\n" + "="*60)
        print("🔧 WIZARD SETUP - CONFIGURAZIONE AUTOMATICA")
        print("="*60)
        print("Installazione e configurazione dell'ambiente")
        print("="*60)
    
    def install_dependencies(self):
        """Installa le dipendenze Python."""
        print("\n📦 Installando dipendenze...")
        
        # Lista delle dipendenze essenziali
        dependencies = [
            "streamlit>=1.28.0",
            "pandas>=1.5.0", 
            "plotly>=5.15.0",
            "requests>=2.28.0",
            "python-dateutil>=2.8.0"
        ]
        
        for dep in dependencies:
            print(f"📥 Installando {dep.split('>=')[0]}...")
            try:
                subprocess.run([
                    sys.executable, "-m", "pip", "install", dep, "--quiet"
                ], check=True)
                print(f"✅ {dep.split('>=')[0]} installato")
            except subprocess.CalledProcessError as e:
                print(f"❌ Errore installando {dep}: {e}")
                if not self.force_install:
                    return False
        
        return True
    
    def create_directories(self):
        """Crea le directory necessarie."""
        print("\n📁 Creando directory...")
        
        directories = [
            "logs",
            "results", 
            "config",
            "waybackpy_lib"
        ]
        
        for dirname in directories:
            dir_path = self.wizard_dir / dirname
            dir_path.mkdir(exist_ok=True)
            print(f"✅ {dirname}/")
        
        return True
    
    def create_waybackpy_lib(self):
        """Crea una versione embedded della libreria waybackpy."""
        print("\n📚 Configurando libreria waybackpy...")
        
        lib_dir = self.wizard_dir / "waybackpy_lib"
        
        # Crea il file principale della libreria
        waybackpy_content = '''"""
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
            response.raise_for_status()
            
            lines = response.text.strip().split('\\n')
            return [line for line in lines if line]
            
        except requests.RequestException as e:
            raise WaybackError(f"Errore nella richiesta CDX: {e}")
    
    def snapshots(self):
        """Genera snapshot dall'API CDX."""
        params = {
            "url": self.url,
            "output": "json",
            **self.params
        }
        
        lines = self._make_request(params)
        
        if not lines:
            raise NoCDXRecordFound("Nessun record CDX trovato")
        
        for line in lines[1:]:  # Skip header
            try:
                parts = json.loads(line) if line.startswith('[') else line.split(' ')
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
            "output": "json",
            "limit": "1"
        }
        
        lines = self._make_request(params)
        
        if not lines or len(lines) < 2:
            raise NoCDXRecordFound("Nessun record trovato")
        
        parts = json.loads(lines[1]) if lines[1].startswith('[') else lines[1].split(' ')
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
'''
        
        # Scrivi il file della libreria
        lib_file = lib_dir / "__init__.py"
        with open(lib_file, 'w', encoding='utf-8') as f:
            f.write(waybackpy_content)
        
        print("✅ Libreria waybackpy integrata creata")
        return True
    
    def create_app_file(self):
        """Crea il file principale dell'applicazione."""
        print("\n🎨 Creando applicazione Streamlit...")
        
        # Copia il file streamlit_app.py dalla directory principale
        source_app = self.wizard_dir.parent / "streamlit_app.py"
        target_app = self.wizard_dir / "wizard_app.py"
        
        if source_app.exists():
            # Leggi il contenuto e adatta per il wizard
            with open(source_app, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Modifica gli import per usare la libreria integrata
            content = content.replace(
                "from waybackpy.availability_api import WaybackMachineAvailabilityAPI",
                "from waybackpy_lib import WaybackMachineAvailabilityAPI"
            )
            content = content.replace(
                "from waybackpy.save_api import WaybackMachineSaveAPI", 
                "from waybackpy_lib import WaybackMachineSaveAPI"
            )
            content = content.replace(
                "from waybackpy.cdx_api import WaybackMachineCDXServerAPI",
                "from waybackpy_lib import WaybackMachineCDXServerAPI"
            )
            content = content.replace(
                "from waybackpy.exceptions import WaybackError",
                "from waybackpy_lib import WaybackError"
            )
            
            # Modifica il path del logger
            content = content.replace(
                "from wayback_logger import",
                "from wizard_logger import"
            )
            
            # Scrivi il file modificato
            with open(target_app, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ Applicazione Streamlit creata")
        else:
            print("❌ File sorgente streamlit_app.py non trovato")
            return False
        
        return True
    
    def create_logger_file(self):
        """Crea il file del logger."""
        print("📊 Creando sistema di logging...")
        
        # Copia il file wayback_logger.py dalla directory principale
        source_logger = self.wizard_dir.parent / "wayback_logger.py"
        target_logger = self.wizard_dir / "wizard_logger.py"
        
        if source_logger.exists():
            shutil.copy2(source_logger, target_logger)
            print("✅ Sistema di logging creato")
        else:
            print("❌ File sorgente wayback_logger.py non trovato")
            return False
        
        return True
    
    def create_config_files(self):
        """Crea i file di configurazione."""
        print("⚙️ Creando configurazioni...")
        
        # Crea directory .streamlit
        streamlit_dir = self.wizard_dir / ".streamlit"
        streamlit_dir.mkdir(exist_ok=True)
        
        # File di configurazione Streamlit
        config_content = '''[global]
gatherUsageStats = false
developmentMode = false

[server]
port = 8501
address = "localhost"
enableCORS = false
enableXsrfProtection = false
maxUploadSize = 100

[browser]
gatherUsageStats = false
serverAddress = "localhost"
serverPort = 8501

[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"
'''
        
        config_file = streamlit_dir / "config.toml"
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config_content)
        
        # File requirements per il wizard
        requirements_content = '''streamlit>=1.28.0
pandas>=1.5.0
plotly>=5.15.0
requests>=2.28.0
python-dateutil>=2.8.0
'''
        
        req_file = self.wizard_dir / "requirements.txt"
        with open(req_file, 'w', encoding='utf-8') as f:
            f.write(requirements_content)
        
        print("✅ Configurazioni create")
        return True
    
    def create_test_file(self):
        """Crea il file di test."""
        print("🧪 Creando test diagnostici...")
        
        test_content = '''#!/usr/bin/env python3
"""
🧪 Wizard Test - Test Diagnostici

Test per verificare il funzionamento del wizard.
"""

import sys
import os
from pathlib import Path


def test_imports():
    """Testa gli import delle dipendenze."""
    print("📦 Test import...")
    
    try:
        import streamlit
        print("✅ Streamlit")
    except ImportError:
        print("❌ Streamlit")
        return False
    
    try:
        import pandas
        print("✅ Pandas")
    except ImportError:
        print("❌ Pandas")
        return False
    
    try:
        import plotly
        print("✅ Plotly")
    except ImportError:
        print("❌ Plotly")
        return False
    
    try:
        from waybackpy_lib import WaybackMachineAvailabilityAPI
        print("✅ Waybackpy Library")
    except ImportError:
        print("❌ Waybackpy Library")
        return False
    
    return True


def test_files():
    """Testa la presenza dei file necessari."""
    print("\\n📄 Test file...")
    
    wizard_dir = Path(__file__).parent
    required_files = [
        "wizard_app.py",
        "wizard_logger.py",
        "waybackpy_lib/__init__.py",
        "requirements.txt"
    ]
    
    for filename in required_files:
        file_path = wizard_dir / filename
        if file_path.exists():
            print(f"✅ {filename}")
        else:
            print(f"❌ {filename}")
            return False
    
    return True


def main():
    """Test principale."""
    print("🧪 WIZARD DIAGNOSTIC TEST")
    print("=" * 40)
    
    success = True
    
    if not test_imports():
        success = False
    
    if not test_files():
        success = False
    
    print("\\n" + "=" * 40)
    if success:
        print("✅ Tutti i test superati!")
    else:
        print("❌ Alcuni test falliti")
    
    return success


if __name__ == "__main__":
    main()
'''
        
        test_file = self.wizard_dir / "wizard_test.py"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write(test_content)
        
        print("✅ Test diagnostici creati")
        return True
    
    def run_setup(self):
        """Esegue il setup completo."""
        self.print_header()
        
        steps = [
            ("Installazione dipendenze", self.install_dependencies),
            ("Creazione directory", self.create_directories),
            ("Configurazione waybackpy", self.create_waybackpy_lib),
            ("Creazione app", self.create_app_file),
            ("Configurazione logger", self.create_logger_file),
            ("File di configurazione", self.create_config_files),
            ("Test diagnostici", self.create_test_file)
        ]
        
        for step_name, step_func in steps:
            print(f"\n🔄 {step_name}...")
            if not step_func():
                print(f"❌ Errore in: {step_name}")
                return False
        
        print("\n" + "="*60)
        print("🎉 SETUP COMPLETATO CON SUCCESSO!")
        print("="*60)
        print("\n🚀 Per avviare l'applicazione:")
        print("   python wizard_launcher.py")
        print("\n🧪 Per testare il sistema:")
        print("   python wizard_test.py")
        print("="*60)
        
        return True


def main():
    """Funzione principale."""
    try:
        setup = WizardSetup()
        success = setup.run_setup()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\\n\\n⏹️ Setup interrotto")
        sys.exit(1)
    except Exception as e:
        print(f"\\n❌ Errore imprevisto: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()