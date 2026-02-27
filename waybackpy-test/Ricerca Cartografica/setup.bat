@echo off
REM Script di setup per PDF Tester - Internet Archive (Windows)
REM Questo script installa le dipendenze e avvia l'applicazione

echo === PDF Tester - Internet Archive ===
echo Setup e avvio dell'applicazione...
echo.

REM Controlla se Python è installato
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python non è installato. Installa Python 3.8 o superiore.
    pause
    exit /b 1
)

echo ✅ Python trovato
for /f "tokens=*" %%i in ('python --version') do echo %%i

REM Controlla se pip è installato
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ pip non è installato. Installa pip per Python.
    pause
    exit /b 1
)

echo ✅ pip trovato
echo.

REM Installa le dipendenze
echo 📦 Installazione delle dipendenze...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo ❌ Errore nell'installazione delle dipendenze
    pause
    exit /b 1
)

echo ✅ Dipendenze installate con successo
echo.
echo 🚀 Avvio dell'applicazione...
echo L'applicazione si aprirà nel browser all'indirizzo: http://localhost:8501
echo Per fermare l'applicazione, premi Ctrl+C nel terminale
echo.

REM Avvia l'applicazione
streamlit run simple_pdf_tester.py

pause