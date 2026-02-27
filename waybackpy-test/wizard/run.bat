@echo off
REM 🧙‍♂️ Wayback Machine API Tester - Wizard Edition
REM Script di avvio per Windows

echo 🧙‍♂️ WAYBACK MACHINE API TESTER - WIZARD EDITION
echo ==================================================

REM Vai nella directory del wizard
cd /d "%~dp0"

REM Verifica Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python non trovato
    echo 💡 Installa Python 3.7+ da: https://python.org/downloads/
    pause
    exit /b 1
)

echo 🐍 Python trovato
python --version

REM Verifica pip
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip non trovato
    echo 🔧 Tentativo di installazione pip...
    python -m ensurepip --upgrade
    if errorlevel 1 (
        echo ❌ Impossibile installare pip
        pause
        exit /b 1
    )
)

echo 📦 pip trovato
pip --version

REM Avvia il wizard launcher
echo 🚀 Avviando PDF Explorer su porta 8505...
python start_pdf_explorer.py

echo 👋 Wizard terminato
pause