#!/usr/bin/env python3
"""
Setup Script per Wayback Machine API Fullstack
Installa dipendenze e configura l'ambiente
"""

import os
import sys
import subprocess
import platform

def run_command(command, description):
    """Esegue un comando e gestisce gli errori."""
    print(f"🔧 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completato")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Errore in {description}: {e}")
        print(f"Output: {e.stdout}")
        print(f"Errore: {e.stderr}")
        return False

def check_python_version():
    """Verifica la versione di Python."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Python 3.7+ richiesto")
        print(f"Versione attuale: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} OK")
    return True

def create_directories():
    """Crea le directory necessarie."""
    directories = [
        'logs',
        'static/css',
        'static/js',
        'static/images',
        'templates',
        'backend'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"📁 Directory creata: {directory}")
    
    return True

def install_dependencies():
    """Installa le dipendenze Python."""
    print("📦 Installazione dipendenze...")
    
    # Aggiorna pip
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Aggiornamento pip"):
        return False
    
    # Installa requirements
    if not run_command(f"{sys.executable} -m pip install -r requirements.txt", "Installazione dipendenze"):
        return False
    
    return True

def create_env_file():
    """Crea file .env con configurazioni di default."""
    env_content = """# Wayback Machine API - Configurazioni Ambiente

# Flask Configuration
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# API Configuration
API_TIMEOUT=30
RATE_LIMIT_REQUESTS=15
RATE_LIMIT_WINDOW=60

# Logging
LOG_LEVEL=INFO
LOG_DIR=logs
"""
    
    if not os.path.exists('.env'):
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ File .env creato")
    else:
        print("ℹ️  File .env già esistente")
    
    return True

def test_installation():
    """Testa l'installazione."""
    print("🧪 Test dell'installazione...")
    
    try:
        # Test import delle dipendenze principali
        import flask
        import waybackpy
        import requests
        
        print("✅ Import delle dipendenze OK")
        
        # Test creazione app Flask
        from app import app
        print("✅ Creazione app Flask OK")
        
        return True
        
    except ImportError as e:
        print(f"❌ Errore nell'import: {e}")
        return False
    except Exception as e:
        print(f"❌ Errore nel test: {e}")
        return False

def main():
    """Funzione principale di setup."""
    print("🚀 Setup Wayback Machine API Fullstack")
    print("=" * 50)
    
    # Verifica sistema
    print(f"🖥️  Sistema: {platform.system()} {platform.release()}")
    print(f"🐍 Python: {sys.version}")
    print("-" * 50)
    
    steps = [
        ("Verifica versione Python", check_python_version),
        ("Creazione directory", create_directories),
        ("Installazione dipendenze", install_dependencies),
        ("Creazione file configurazione", create_env_file),
        ("Test installazione", test_installation)
    ]
    
    for step_name, step_function in steps:
        print(f"\n📋 {step_name}")
        if not step_function():
            print(f"\n❌ Setup fallito al passo: {step_name}")
            sys.exit(1)
    
    print("\n" + "=" * 50)
    print("🎉 Setup completato con successo!")
    print("\n📋 Prossimi passi:")
    print("1. Avvia il server: python run.py")
    print("2. Apri browser su: http://localhost:5000")
    print("3. Leggi la documentazione: http://localhost:5000/api")
    print("\n💡 Per sviluppo:")
    print("- Modifica .env per configurazioni personalizzate")
    print("- Usa FLASK_DEBUG=False per produzione")
    print("- Controlla logs/ per file di log")

if __name__ == '__main__':
    main()