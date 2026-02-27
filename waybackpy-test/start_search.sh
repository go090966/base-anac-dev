#!/bin/bash
# Script di avvio rapido per Wayback Search Engine
# macOS/Linux

echo "🔍 Wayback Machine Search Engine"
echo "=================================="
echo ""

# Verifica Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 non trovato. Installalo prima di continuare."
    exit 1
fi

echo "✅ Python 3 trovato: $(python3 --version)"
echo ""

# Verifica dipendenze
echo "📦 Verifica dipendenze..."
python3 -c "import streamlit, beautifulsoup4" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Dipendenze mancanti. Installazione in corso..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "❌ Errore nell'installazione delle dipendenze"
        exit 1
    fi
    echo "✅ Dipendenze installate!"
else
    echo "✅ Dipendenze già installate"
fi

echo ""
echo "🚀 Avvio Search Engine..."
echo "📍 URL: http://localhost:8502"
echo ""
echo "💡 Premi Ctrl+C per terminare"
echo ""

# Avvia Streamlit
python3 start_search_engine.py
