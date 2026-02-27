#!/usr/bin/env python3
"""
Avvio rapido del Wayback Search Engine

Script per avviare l'interfaccia del motore di ricerca
"""

import subprocess
import sys
import os


def check_dependencies():
    """Verifica dipendenze necessarie"""
    required = ['streamlit', 'beautifulsoup4', 'lxml']
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print("⚠️  Dipendenze mancanti:", ', '.join(missing))
        print("\n📦 Installazione in corso...")
        subprocess.check_call([
            sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
        ])
        print("✅ Dipendenze installate!")


def main():
    """Avvia il search engine"""
    print("🔍 Wayback Machine Search Engine")
    print("=" * 50)
    
    # Verifica dipendenze
    check_dependencies()
    
    # Avvia Streamlit
    print("\n🚀 Avvio interfaccia web...")
    print("📍 URL: http://localhost:8502")
    print("\n💡 Premi Ctrl+C per terminare\n")
    
    try:
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run',
            'search_interface.py',
            '--server.port=8502',
            '--server.headless=true'
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Arrivederci!")


if __name__ == "__main__":
    main()
