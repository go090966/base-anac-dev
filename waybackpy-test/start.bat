@echo off
REM Script di avvio per Wayback Machine API Tester (Windows)

echo 🕰️ WAYBACK MACHINE API TESTER
echo ==============================

REM Verifica che Python sia installato
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python non trovato. Installa Python 3.7+
    pause
    exit /b 1
)

REM Verifica che pip sia installato
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip non trovato. Installa pip
    pause
    exit /b 1
)

REM Esegui il setup se necessario
if not exist "waybackpy-master" (
    echo 🔧 Primo avvio - eseguendo setup...
    python setup.py
    if errorlevel 1 (
        echo ❌ Setup fallito
        pause
        exit /b 1
    )
    echo ✅ Setup completato
)

REM Avvia l'applicazione
echo 🚀 Avviando l'applicazione...
python start_app.py

pause