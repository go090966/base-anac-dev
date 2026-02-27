#!/usr/bin/env python3
"""
Script di Setup per Wayback Machine API Tester

Questo script automatizza l'installazione e la configurazione
dell'ambiente per l'applicazione Wayback Machine API Tester.
"""

import os
import sys
import subprocess
import zipfile
from pathlib import Path


def print_header():
    """Stampa l'intestazione del setup."""
    print("\n" + "="*60)
    print("🚀 WAYBACK MACHINE API TESTER - SETUP")
    print("="*60)
    print("Configurazione automatica dell'ambiente di sviluppo")
    print("="*60)


def check_python_version():
    """Verifica la versione di Python."""
    print("\n🐍 Verificando versione Python...")
    
    if sys.version_info < (3, 7):
        print("❌ Python 3.7+ richiesto")
        print(f"   Versione corrente: {sys.version}")
        return False
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    return True


def install_requirements():
    """Installa le dipendenze da requirements.txt."""
    print("\n📦 Installando dipendenze...")
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print("❌ File requirements.txt non trovato")
        return False
    
    try:
        subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], check=True)
        print("✅ Dipendenze installate con successo")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Errore nell'installazione: {e}")
        return False


def extract_waybackpy():
    """Estrae la libreria waybackpy se necessario."""
    print("\n📚 Configurando libreria waybackpy...")
    
    wayback_dir = Path("waybackpy-master")
    wayback_zip = Path("waybackpy-master.zip")
    
    if wayback_dir.exists():
        print("✅ Libreria waybackpy già configurata")
        return True
    
    if not wayback_zip.exists():
        print("❌ File waybackpy-master.zip non trovato")
        print("💡 Scarica waybackpy da: https://github.com/akamhy/waybackpy")
        return False
    
    try:
        with zipfile.ZipFile(wayback_zip, 'r') as zip_ref:
            zip_ref.extractall('.')
        print("✅ Libreria waybackpy estratta")
        return True
    except Exception as e:
        print(f"❌ Errore nell'estrazione: {e}")
        return False


def create_directories():
    """Crea le directory necessarie."""
    print("\n📁 Creando directory...")
    
    directories = ["logs", "Risultati"]
    
    for directory in directories:
        dir_path = Path(directory)
        if not dir_path.exists():
            dir_path.mkdir(exist_ok=True)
            print(f"✅ Creata directory: {directory}")
        else:
            print(f"ℹ️  Directory già esistente: {directory}")
    
    return True


def test_installation():
    """Testa l'installazione."""
    print("\n🧪 Testando installazione...")
    
    try:
        # Test import waybackpy
        sys.path.insert(0, str(Path("waybackpy-master")))
        from waybackpy.availability_api import WaybackMachineAvailabilityAPI
        print("✅ waybackpy importato correttamente")
        
        # Test import streamlit
        import streamlit
        print("✅ Streamlit importato correttamente")
        
        # Test import pandas
        import pandas
        print("✅ Pandas importato correttamente")
        
        # Test import plotly
        import plotly
        print("✅ Plotly importato correttamente")
        
        return True
    
    except ImportError as e:
        print(f"❌ Errore nell'importazione: {e}")
        return False


def show_next_steps():
    """Mostra i prossimi passi."""
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETATO CON SUCCESSO!")
    print("="*60)
    print("\n📋 PROSSIMI PASSI:")
    print("1. 🌐 Avvia l'interfaccia web:")
    print("   streamlit run streamlit_app.py")
    print("\n2. 🎮 Oppure usa l'interfaccia interattiva:")
    print("   python interactive_wayback_tester.py")
    print("\n3. 🚀 Oppure usa il launcher principale:")
    print("   python run_tests.py")
    print("\n💡 SUGGERIMENTI:")
    print("   - Inizia con l'interfaccia web Streamlit (opzione 1)")
    print("   - Leggi il README.md per la documentazione completa")
    print("   - Usa responsabilmente le API per evitare rate limiting")
    print("="*60)


def main():
    """Funzione principale del setup."""
    print_header()
    
    # Verifica Python
    if not check_python_version():
        return False
    
    # Installa dipendenze
    if not install_requirements():
        return False
    
    # Estrai waybackpy
    if not extract_waybackpy():
        return False
    
    # Crea directory
    if not create_directories():
        return False
    
    # Testa installazione
    if not test_installation():
        return False
    
    # Mostra prossimi passi
    show_next_steps()
    
    return True


if __name__ == "__main__":
    try:
        success = main()
        if not success:
            print("\n❌ Setup fallito. Controlla gli errori sopra.")
            sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⏹️ Setup interrotto dall'utente")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Errore imprevisto durante il setup: {e}")
        sys.exit(1)