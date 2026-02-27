#!/bin/bash

# 🧙‍♂️ Wayback Machine API Tester - Wizard Edition
# Script di avvio per macOS/Linux

echo "🧙‍♂️ WAYBACK MACHINE API TESTER - WIZARD EDITION"
echo "=================================================="

# Vai nella directory del wizard
cd "$(dirname "$0")"

# Verifica Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 non trovato"
    echo "💡 Installa Python 3.7+ da: https://python.org/downloads/"
    read -p "⏎ Premi Invio per uscire..."
    exit 1
fi

echo "🐍 Python trovato: $(python3 --version)"

# Verifica pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 non trovato"
    echo "🔧 Tentativo di installazione pip..."
    python3 -m ensurepip --upgrade
    if [ $? -ne 0 ]; then
        echo "❌ Impossibile installare pip"
        read -p "⏎ Premi Invio per uscire..."
        exit 1
    fi
fi

echo "📦 pip trovato: $(pip3 --version)"

# Avvia il wizard launcher
echo "🚀 Avviando Wizard Launcher..."
python3 wizard_launcher.py --direct

echo "👋 Wizard terminato"