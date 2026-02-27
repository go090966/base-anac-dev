#!/bin/bash

# Script di avvio per Wayback Machine API Tester (macOS/Linux)

echo "🕰️ WAYBACK MACHINE API TESTER"
echo "=============================="

# Verifica che Python sia installato
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 non trovato. Installa Python 3.7+"
    exit 1
fi

# Verifica che pip sia installato
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 non trovato. Installa pip"
    exit 1
fi

# Esegui il setup se necessario
if [ ! -d "waybackpy-master" ] || [ ! -f "logs/.setup_complete" ]; then
    echo "🔧 Primo avvio - eseguendo setup..."
    python3 setup.py
    
    if [ $? -eq 0 ]; then
        mkdir -p logs
        touch logs/.setup_complete
        echo "✅ Setup completato"
    else
        echo "❌ Setup fallito"
        exit 1
    fi
fi

# Avvia l'applicazione
echo "🚀 Avviando l'applicazione..."
python3 start_app.py