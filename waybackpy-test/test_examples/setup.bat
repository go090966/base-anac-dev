@echo off
REM Wayback Machine API Test Application - Setup Script for Windows
REM Questo script automatizza l'installazione e la configurazione dell'applicazione

setlocal enabledelayedexpansion

echo 🚀 Wayback Machine API Test Application - Setup
echo ================================================
echo.

REM Controlla se Python è installato
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Errore: Python non è installato.
    echo    Installa Python 3.8 o superiore da https://python.org e riprova.
    pause
    exit /b 1
)

REM Mostra la versione di Python
for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✅ !PYTHON_VERSION! trovato

REM Controlla se pip è installato
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Errore: pip non è installato.
    echo    Reinstalla Python con pip incluso.
    pause
    exit /b 1
)

echo ✅ pip trovato
echo.

REM Chiedi se creare un ambiente virtuale
set /p "create_venv=🤔 Vuoi creare un ambiente virtuale? (raccomandato) [Y/n]: "
if "!create_venv!"=="" set create_venv=Y

if /i "!create_venv!"=="Y" (
    echo 📦 Creazione ambiente virtuale...
    
    REM Rimuovi ambiente esistente se presente
    if exist "wayback_env" (
        echo 🗑️  Rimozione ambiente virtuale esistente...
        rmdir /s /q wayback_env
    )
    
    REM Crea nuovo ambiente virtuale
    python -m venv wayback_env
    
    REM Attiva l'ambiente virtuale
    call wayback_env\Scripts\activate.bat
    
    echo ✅ Ambiente virtuale creato e attivato
) else (
    echo ⚠️  Installazione nell'ambiente Python globale
)

echo.
echo 📥 Installazione dipendenze...

REM Aggiorna pip
pip install --upgrade pip

REM Installa le dipendenze
if exist "requirements.txt" (
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ Errore durante l'installazione delle dipendenze
        pause
        exit /b 1
    )
    echo ✅ Dipendenze installate con successo
) else (
    echo ❌ Errore: File requirements.txt non trovato
    pause
    exit /b 1
)

echo.
echo 🔍 Verifica installazione...

REM Verifica che Streamlit sia installato
streamlit --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Errore: Streamlit non installato correttamente
    pause
    exit /b 1
) else (
    echo ✅ Streamlit installato correttamente
)

REM Verifica che waybackpy sia installato
python -c "import waybackpy" >nul 2>&1
if errorlevel 1 (
    echo ❌ Errore: waybackpy non installato correttamente
    pause
    exit /b 1
) else (
    echo ✅ waybackpy installato correttamente
)

REM Crea cartella logs se non esiste
if not exist "logs" (
    mkdir logs
    echo ✅ Cartella logs creata
)

echo.
echo 🎉 Installazione completata con successo!
echo.
echo 📋 Prossimi passi:
echo.

if /i "!create_venv!"=="Y" (
    echo 1. Attiva l'ambiente virtuale (se non già attivo):
    echo    wayback_env\Scripts\activate.bat
    echo.
)

echo 2. Avvia l'applicazione:
echo    streamlit run streamlit_app.py
echo.
echo 3. Apri il browser su: http://localhost:8501
echo.
echo 📚 Per maggiori informazioni, consulta il file README.md
echo.

REM Chiedi se avviare immediatamente l'applicazione
set /p "start_app=🚀 Vuoi avviare l'applicazione ora? [Y/n]: "
if "!start_app!"=="" set start_app=Y

if /i "!start_app!"=="Y" (
    echo.
    echo 🌟 Avvio dell'applicazione...
    echo    L'applicazione sarà disponibile su: http://localhost:8501
    echo    Premi Ctrl+C per fermare l'applicazione
    echo.
    
    REM Verifica che il file streamlit_app.py esista
    if exist "streamlit_app.py" (
        streamlit run streamlit_app.py
    ) else (
        echo ❌ Errore: File streamlit_app.py non trovato nella directory corrente
        echo    Assicurati di essere nella cartella corretta
        pause
        exit /b 1
    )
) else (
    echo.
    echo ✨ Setup completato! Esegui 'streamlit run streamlit_app.py' quando sei pronto.
    pause
)