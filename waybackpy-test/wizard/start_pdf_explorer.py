#!/usr/bin/env python3
"""
🚀 Start PDF Explorer - Avvio Diretto

Script per avviare direttamente l'applicazione PDF Explorer
sulla porta 8505 per evitare conflitti.
"""

import subprocess
import sys
import os
from pathlib import Path


def main():
    """Avvia l'applicazione PDF Explorer."""
    
    print("🚀 Avviando Simple PDF Explorer...")
    print("🌐 L'applicazione sarà disponibile su: http://localhost:8505")
    print("⏹️  Premi Ctrl+C per fermare")
    print("-" * 60)
    
    # Vai nella directory del wizard
    wizard_dir = Path(__file__).parent
    os.chdir(wizard_dir)
    
    try:
        # Avvia Streamlit sulla porta 8505
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "simple_pdf_explorer.py",
            "--server.port", "8505",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Applicazione fermata dall'utente")
    except Exception as e:
        print(f"\n❌ Errore nell'avvio: {e}")


if __name__ == "__main__":
    main()