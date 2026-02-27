# 🚀 Guida Rapida - Wayback Machine API Tester

## Installazione Veloce

### Su macOS/Linux:
```bash
./setup.sh
```

### Su Windows:
```cmd
setup.bat
```

### Installazione Manuale:
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## 🎯 Test Rapidi

### 1. Test Availability (5 secondi)
- Apri l'app su `http://localhost:8501`
- Vai a "🔍 Test API Availability"
- Inserisci: `https://www.google.com`
- Clicca "Testa Availability"

### 2. Test Save (30 secondi)
- Vai a "💾 Test API Save"
- Inserisci: `https://example.com`
- Clicca "Salva nell'Archivio"

### 3. Test CDX (10 secondi)
- Vai a "📚 Test API CDX"
- Inserisci: `https://www.wikipedia.org`
- Imposta date: 2023-01-01 a 2024-01-01
- Clicca "Esegui Ricerca CDX"

## 📁 File Inclusi

- `streamlit_app.py` - Applicazione principale
- `wayback_logger.py` - Sistema di logging
- `requirements.txt` - Dipendenze Python
- `setup.sh` / `setup.bat` - Script di installazione
- `config.py` - Configurazioni avanzate
- `example_urls.txt` - URL di esempio per test
- `README.md` - Documentazione completa

## 🔧 Personalizzazione

Modifica `config.py` per:
- Cambiare timeout API
- Personalizzare UI
- Configurare logging
- Aggiungere URL predefiniti

## 📊 Funzionalità Principali

✅ **Test API Availability** - Verifica archivi esistenti  
✅ **Test API Save** - Salva nuove pagine  
✅ **Test API CDX** - Ricerca avanzata con filtri  
✅ **Dashboard Analytics** - Grafici e statistiche  
✅ **Logging Completo** - Monitoraggio in tempo reale  
✅ **Export Dati** - CSV, JSON per analisi  

## 🆘 Problemi?

1. **Errore dipendenze**: Esegui `pip install -r requirements.txt`
2. **Porta occupata**: Usa `streamlit run streamlit_app.py --server.port 8502`
3. **Timeout API**: Aumenta `API_TIMEOUT` in `config.py`
4. **Log completi**: Controlla `logs/wayback_api_YYYYMMDD.log`

## 🌟 Pronto in 30 secondi!

```bash
cd test_examples
./setup.sh
# L'app si aprirà automaticamente su http://localhost:8501
```

**Buon testing! 🕰️**