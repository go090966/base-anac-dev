#!/usr/bin/env python3
"""
Script di Avvio Rapido per Wayback Machine API Tester

Questo script avvia automaticamente l'applicazione Streamlit
con le configurazioni ottimali.
"""

import os
import sys
import subprocess
from pathlib import Path


def check_dependencies():
    """Verifica che le dipendenze siano installate."""
    
    try:
        import streamlit
        import pandas
        import plotly
        return True
    except ImportError as e:
        print(f"❌ Dipendenza mancante: {e}")
        print("💡 Esegui: python setup.py")
        return False


def check_waybackpy():
    """Verifica che waybackpy sia disponibile."""
    
    wayback_dir = Path("waybackpy-master")
    if not wayback_dir.exists():
        print("❌ Directory waybackpy-master non trovata")
        print("💡 Esegui: python setup.py")
        return False
    
    try:
        sys.path.insert(0, str(wayback_dir))
        from waybackpy.availability_api import WaybackMachineAvailabilityAPI
        return True
    except ImportError as e:
        print(f"❌ Errore nell'importazione waybackpy: {e}")
        return False


def start_streamlit():
    """Avvia l'applicazione Streamlit."""
    
    print("🚀 Avviando Wayback Machine API Tester...")
    print("🌐 L'applicazione sarà disponibile su: http://localhost:8501")
    print("⏹️  Premi Ctrl+C per fermare l'applicazione")
    print("-" * 60)
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Applicazione fermata dall'utente")
    except Exception as e:
        print(f"\n❌ Errore nell'avvio: {e}")


def main():
    """Funzione principale."""
    
    print("\n🕰️ WAYBACK MACHINE API TESTER")
    print("=" * 40)
    
    # Verifica dipendenze
    if not check_dependencies():
        return False
    
    # Verifica waybackpy
    if not check_waybackpy():
        return False
    
    # Avvia Streamlit
    start_streamlit()
    
    return True


if __name__ == "__main__":
    main()