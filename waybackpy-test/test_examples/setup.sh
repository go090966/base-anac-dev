#!/bin/bash

# Wayback Machine API Test Application - Setup Script
# Questo script automatizza l'installazione e la configurazione dell'applicazione

set -e  # Esci se qualsiasi comando fallisce

echo "🚀 Wayback Machine API Test Application - Setup"
echo "================================================"
echo

# Controlla se Python è installato
if ! command -v python3 &> /dev/null; then
    echo "❌ Errore: Python 3 non è installato."
    echo "   Installa Python 3.8 o superiore e riprova."
    exit 1
fi

# Mostra la versione di Python
PYTHON_VERSION=$(python3 --version)
echo "✅ $PYTHON_VERSION trovato"

# Controlla se pip è installato
if ! command -v pip3 &> /dev/null; then
    echo "❌ Errore: pip3 non è installato."
    echo "   Installa pip e riprova."
    exit 1
fi

echo "✅ pip3 trovato"
echo

# Chiedi se creare un ambiente virtuale
read -p "🤔 Vuoi creare un ambiente virtuale? (raccomandato) [Y/n]: " create_venv
create_venv=${create_venv:-Y}

if [[ $create_venv =~ ^[Yy]$ ]]; then
    echo "📦 Creazione ambiente virtuale..."
    
    # Rimuovi ambiente esistente se presente
    if [ -d "wayback_env" ]; then
        echo "🗑️  Rimozione ambiente virtuale esistente..."
        rm -rf wayback_env
    fi
    
    # Crea nuovo ambiente virtuale
    python3 -m venv wayback_env
    
    # Attiva l'ambiente virtuale
    source wayback_env/bin/activate
    
    echo "✅ Ambiente virtuale creato e attivato"
else
    echo "⚠️  Installazione nell'ambiente Python globale"
fi

echo
echo "📥 Installazione dipendenze..."

# Aggiorna pip
pip install --upgrade pip

# Installa le dipendenze
if [ -f "requirements.txt" ]; then
    pip install -r requirements.txt
    echo "✅ Dipendenze installate con successo"
else
    echo "❌ Errore: File requirements.txt non trovato"
    exit 1
fi

echo
echo "🔍 Verifica installazione..."

# Verifica che Streamlit sia installato
if command -v streamlit &> /dev/null; then
    echo "✅ Streamlit installato correttamente"
else
    echo "❌ Errore: Streamlit non installato correttamente"
    exit 1
fi

# Verifica che waybackpy sia installato
python3 -c "import waybackpy" 2>/dev/null && echo "✅ waybackpy installato correttamente" || {
    echo "❌ Errore: waybackpy non installato correttamente"
    exit 1
}

# Crea cartella logs se non esiste
if [ ! -d "logs" ]; then
    mkdir logs
    echo "✅ Cartella logs creata"
fi

echo
echo "🎉 Installazione completata con successo!"
echo
echo "📋 Prossimi passi:"
echo

if [[ $create_venv =~ ^[Yy]$ ]]; then
    echo "1. Attiva l'ambiente virtuale (se non già attivo):"
    echo "   source wayback_env/bin/activate"
    echo
fi

echo "2. Avvia l'applicazione:"
echo "   streamlit run streamlit_app.py"
echo
echo "3. Apri il browser su: http://localhost:8501"
echo
echo "📚 Per maggiori informazioni, consulta il file README.md"
echo

# Chiedi se avviare immediatamente l'applicazione
read -p "🚀 Vuoi avviare l'applicazione ora? [Y/n]: " start_app
start_app=${start_app:-Y}

if [[ $start_app =~ ^[Yy]$ ]]; then
    echo
    echo "🌟 Avvio dell'applicazione..."
    echo "   L'applicazione sarà disponibile su: http://localhost:8501"
    echo "   Premi Ctrl+C per fermare l'applicazione"
    echo
    
    # Verifica che il file streamlit_app.py esista
    if [ -f "streamlit_app.py" ]; then
        streamlit run streamlit_app.py
    else
        echo "❌ Errore: File streamlit_app.py non trovato nella directory corrente"
        echo "   Assicurati di essere nella cartella corretta"
        exit 1
    fi
else
    echo
    echo "✨ Setup completato! Esegui 'streamlit run streamlit_app.py' quando sei pronto."
fi