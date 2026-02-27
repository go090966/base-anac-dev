#!/bin/bash

# Script di setup per PDF Tester - Internet Archive
# Questo script installa le dipendenze e avvia l'applicazione

echo "=== PDF Tester - Internet Archive ==="
echo "Setup e avvio dell'applicazione..."
echo ""

# Controlla se Python è installato
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 non è installato. Installa Python 3.8 o superiore."
    exit 1
fi

echo "✅ Python 3 trovato: $(python3 --version)"

# Controlla se pip è installato
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 non è installato. Installa pip per Python 3."
    exit 1
fi

echo "✅ pip3 trovato"
echo ""

# Installa le dipendenze
echo "📦 Installazione delle dipendenze..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dipendenze installate con successo"
else
    echo "❌ Errore nell'installazione delle dipendenze"
    exit 1
fi

echo ""
echo "🚀 Avvio dell'applicazione..."
echo "L'applicazione si aprirà nel browser all'indirizzo: http://localhost:8501"
echo "Per fermare l'applicazione, premi Ctrl+C nel terminale"
echo ""

# Avvia l'applicazione
streamlit run simple_pdf_tester.py