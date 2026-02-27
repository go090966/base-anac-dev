# 🌐 Wayback Machine API Test Suite

Una suite completa di test e strumenti per esplorare e testare le API di Wayback Machine utilizzando la libreria `waybackpy`.

## 📋 Panoramica

Questo progetto fornisce un set completo di strumenti per:
- ✅ Testare tutte le API di Wayback Machine (Availability, Save, CDX)
- 🎮 Interfaccia interattiva per esplorare archivi web
- 📊 Sistema di logging avanzato per monitorare le chiamate API
- 🔧 Gestione intelligente degli errori con retry automatico
- 📈 Metriche dettagliate sulle performance

## 🚀 Avvio Rapido

### 🎯 Avvio con Un Click

**macOS/Linux:**
```bash
./start.sh
```

**Windows:**
```cmd
start.bat
```

### 🔍 Avvio Search Engine (NUOVO!)

**Motore di ricerca full-text per archivi:**
```bash
python start_search_engine.py
```
Interfaccia disponibile su: http://localhost:8502

Vedi [SEARCH_ENGINE_GUIDE.md](SEARCH_ENGINE_GUIDE.md) per la guida completa.

### 🔧 Setup Manuale

**1. Setup automatico (raccomandato):**
```bash
python setup.py
```

**2. Test completo del setup:**
```bash
python test_complete_setup.py
```

**3. Avvio dell'applicazione:**
```bash
python start_app.py
```

### 📦 Installazione Manuale delle Dipendenze

```bash
pip install -r requirements.txt
```

### 🌐 Interfaccia Web Streamlit (Raccomandato)

**Avvio rapido:**
```bash
python start_app.py
```

**Avvio manuale:**
```bash
streamlit run streamlit_app.py
```

L'applicazione sarà disponibile su:
- **URL Locale:** http://localhost:8501
- **URL di Rete:** http://[your-ip]:8501

### Test da Riga di Comando

**Modo più semplice - Launcher principale:**
```bash
python run_tests.py
```

**Interfaccia interattiva (Console):**
```bash
python interactive_wayback_tester.py
```

**Test con logging avanzato:**
```bash
python test_with_logging.py
```

## 📁 Struttura del Progetto

```
waybackpy-test/
├── 📄 streamlit_app.py               # 🌐 Interfaccia Web Streamlit (PRINCIPALE)
├── 📄 start_app.py                   # 🚀 Script di avvio rapido
├── 📄 setup.py                       # 🔧 Script di setup automatico
├── 📄 test_complete_setup.py         # 🧪 Test completo del sistema
├── 📄 run_tests.py                   # 🚀 Launcher principale
├── 📄 interactive_wayback_tester.py  # 🎮 Interfaccia interattiva console
├── 📄 wayback_logger.py              # 📊 Sistema di logging avanzato
├── 📄 test_availability_app.py       # 🔍 Test Availability API
├── 📄 test_save_app.py               # 💾 Test Save API
├── 📄 test_cdx_app.py                # 📸 Test CDX API
├── 🔍 search_engine.py               # 🆕 Motore di ricerca full-text
├── 🔍 search_interface.py            # 🆕 Interfaccia web search engine
├── 🔍 start_search_engine.py         # 🆕 Avvio rapido search engine
├── 🔍 test_search_engine.py          # 🆕 Test search engine
├── 🔍 example_search_usage.py        # 🆕 Esempi pratici
├── 📄 requirements.txt               # 📦 Dipendenze Python
├── 📄 start.sh                       # 🐧 Script avvio Linux/macOS
├── 📄 start.bat                      # 🪟 Script avvio Windows
├── 📄 README.md                      # 📖 Questa documentazione
├── 📄 SEARCH_ENGINE_GUIDE.md         # 🆕 Guida search engine
├── 📁 .streamlit/                    # ⚙️ Configurazioni Streamlit
├── 📁 waybackpy-master/              # 📚 Libreria waybackpy
├── 📁 logs/                          # 📋 File di log (auto-creata)
└── 📁 Risultati/                     # 💾 Risultati esportati (auto-creata)
```

## 🌐 Interfaccia Web Streamlit

L'applicazione web offre un'interfaccia moderna e intuitiva con:

### 🎯 Funzionalità Principali
- **🧙‍♂️ Wizard Guidato:** Processo step-by-step per principianti
- **📄 PDF Scanner:** Trova e analizza file PDF negli archivi
- **🔍 Search Engine:** 🆕 Motore di ricerca full-text negli archivi indicizzati
- **📊 Dashboard Interattiva:** Panoramica completa delle API e metriche
- **🔍 Test API in Tempo Reale:** Interfaccia grafica per testare tutte le API
- **📈 Visualizzazioni Avanzate:** Grafici e tabelle per analizzare i risultati
- **📋 Sistema di Logging Integrato:** Monitoraggio avanzato delle chiamate API
- **⚙️ Configurazioni Personalizzabili:** Impostazioni avanzate per ogni API
- **🚦 Rate Limiting Intelligente:** Rispetto automatico dei limiti API
- **🔄 Setup Automatico:** Installazione e configurazione con un comando

### 📊 Sezioni dell'Interfaccia
1. **🏠 Dashboard:** Panoramica generale con metriche e statistiche
2. **🔍 Availability API:** Test di disponibilità degli snapshot
3. **💾 Save API:** Salvataggio di nuove pagine nell'archivio
4. **📊 CDX API:** Ricerca avanzata negli snapshot storici
5. **📄 PDF Scanner:** Trova e analizza file PDF negli archivi
6. **📈 Analytics:** Visualizzazioni e report delle performance
7. **⚙️ Configurazioni:** Impostazioni avanzate del sistema

### 🧙‍♂️ Modalità Wizard
- **Processo Guidato:** Step-by-step per principianti
- **Test Automatici:** Sequenza ottimizzata di test
- **Spiegazioni Integrate:** Aiuto contestuale per ogni passaggio
- **Risultati Visualizzati:** Feedback immediato per ogni operazione

### 🎨 Caratteristiche UI/UX
- **Design Responsivo:** Ottimizzato per desktop e mobile
- **Tema Moderno:** Interfaccia pulita e professionale
- **Feedback Visivo:** Indicatori di stato e progress bar
- **Export Dati:** Possibilità di esportare risultati in CSV/JSON

## 🔧 Componenti Principali

### 1. 🚀 Launcher Principale (`run_tests.py`)

Il punto di ingresso principale che offre un menu per:
- Eseguire test individuali per ogni API
- Avviare l'interfaccia interattiva
- Eseguire test completi automatici
- Visualizzare la struttura del progetto

**Utilizzo:**
```bash
python run_tests.py
```

### 2. 🎮 Interfaccia Interattiva (`interactive_wayback_tester.py`)

Un'interfaccia utente completa per esplorare le API Wayback Machine:

#### 🔍 Availability API
- Trova archivi più vecchi, recenti o vicini a date specifiche
- Supporta diversi formati di data (YYYY, YYYY-MM, YYYY-MM-DD)
- Copia automatica degli URL negli appunti

#### 💾 Save API
- Salva nuovi URL nella Wayback Machine
- Conferma prima del salvataggio per evitare spam
- Mostra informazioni su cache e timestamp

#### 📸 CDX API
- Esplora snapshot storici con filtri avanzati
- Ricerca per periodo temporale
- Analisi di pattern di archiviazione

**Caratteristiche:**
- 🌐 Aggiunta automatica di `https://` agli URL
- ⚙️ Configurazione User Agent personalizzabile
- 📅 Supporto formati data flessibili
- 🔄 Gestione URL corrente per test multipli

### 3. 📊 Sistema di Logging (`wayback_logger.py`)

Sistema avanzato per monitorare e analizzare le chiamate API:

#### Funzionalità
- **📋 Logging strutturato** con timestamp e dettagli completi
- **📈 Metriche in tempo reale** (successi, errori, tempi di risposta)
- **🔄 Retry automatico** per errori temporanei
- **💾 Persistenza** dei log su file giornalieri
- **🧹 Pulizia automatica** dei log vecchi

#### Metriche Tracciate
- Numero totale di chiamate API
- Tasso di successo/fallimento
- Tempo medio di risposta
- Distribuzione per tipo di API
- Categorizzazione degli errori

### 4. 🧪 Test Specializzati

#### 🔍 Test Availability API (`test_availability_app.py`)
- Test completi per `oldest()`, `newest()`, `near()`
- Gestione errori specifici
- Analisi delle rappresentazioni stringa

#### 💾 Test Save API (`test_save_app.py`)
- Test di salvataggio con monitoraggio
- Gestione cache e rate limiting
- Analisi dei risultati di salvataggio

#### 📸 Test CDX API (`test_cdx_app.py`)
- Recupero snapshot con filtri complessi
- Test di paginazione per grandi dataset
- Analisi pattern temporali

## 📖 Esempi di Utilizzo

### Esempio Base - Availability API

```python
from waybackpy.availability_api import WaybackMachineAvailabilityAPI

# Crea l'API
api = WaybackMachineAvailabilityAPI(
    "https://example.com",
    "Mozilla/5.0 (compatible; TestBot/1.0)"
)

# Trova l'archivio più vecchio
oldest = api.oldest()
print(f"Archivio più vecchio: {oldest.archive_url}")
print(f"Data: {oldest.timestamp()}")

# Trova l'archivio più recente
newest = api.newest()
print(f"Archivio più recente: {newest.archive_url}")

# Trova archivio vicino a una data
near = api.near(year=2020, month=6, day=15)
print(f"Archivio vicino al 2020-06-15: {near.archive_url}")
```

### Esempio Avanzato - CDX API con Filtri

```python
from waybackpy.cdx_api import WaybackMachineCDXServerAPI

# Crea l'API con filtri
cdx = WaybackMachineCDXServerAPI(
    url="https://example.com",
    user_agent="Mozilla/5.0 (compatible; TestBot/1.0)",
    start_timestamp="20200101",
    end_timestamp="20201231",
    filters=["statuscode:200"],
    limit="10"
)

# Recupera snapshot
for snapshot in cdx.snapshots():
    print(f"Data: {snapshot.datetime_timestamp}")
    print(f"URL: {snapshot.original}")
    print(f"Status: {snapshot.statuscode}")
    print(f"Dimensione: {snapshot.length} bytes")
    print("-" * 40)
```

### Esempio con Logging

```python
from wayback_logger import get_logger, get_error_handler

# Configura logging
logger = get_logger(log_level="INFO")
error_handler = get_error_handler(max_retries=3)

# Le chiamate API vengono automaticamente loggate
# Vedi test_with_logging.py per esempi completi
```

## 🎯 Casi d'Uso Principali

### 1. 🔍 Ricerca Archivi Storici
- Trova quando un sito è stato archiviato per la prima volta
- Verifica l'ultimo archivio disponibile
- Cerca archivi vicini a eventi specifici

### 2. 📊 Analisi Temporale
- Studia la frequenza di archiviazione di un sito
- Analizza cambiamenti nel tempo
- Identifica periodi di inattività

### 3. 💾 Archiviazione Proattiva
- Salva contenuti importanti prima che scompaiano
- Crea backup di pagine critiche
- Monitora il processo di archiviazione

### 4. 🧪 Sviluppo e Testing
- Testa integrazioni con Wayback Machine
- Valuta performance delle API
- Debug di problemi di connettività

## ⚙️ Configurazione Avanzata

### Logging

```python
# Livelli di logging disponibili
logger = get_logger(log_level="DEBUG")    # Dettagliato
logger = get_logger(log_level="INFO")     # Normale
logger = get_logger(log_level="WARNING")  # Solo errori
```

### Retry Logic

```python
# Configura retry automatico
error_handler = get_error_handler(max_retries=5)

# Errori che attivano retry automatico:
# - Rate limiting (429)
# - Timeout di rete
# - Errori di connessione temporanei
```

### User Agent

```python
# User Agent personalizzato (raccomandato)
user_agent = "MioProgetto/1.0 (contatto@example.com)"

# User Agent di default (browser-like)
user_agent = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)
```

## 🚨 Gestione Errori

### Errori Comuni e Soluzioni

#### `ArchiveNotInAvailabilityAPIResponse`
- **Causa:** Nessun archivio trovato per l'URL
- **Soluzione:** Verifica che l'URL sia corretto e sia stato archiviato

#### `TooManyRequestsError`
- **Causa:** Rate limiting attivato
- **Soluzione:** Attendi qualche minuto o usa retry automatico

#### `NoCDXRecordFound`
- **Causa:** Nessun record CDX per i filtri specificati
- **Soluzione:** Amplia i criteri di ricerca o cambia periodo temporale

#### `MaximumSaveRetriesExceeded`
- **Causa:** Impossibile salvare l'URL dopo diversi tentativi
- **Soluzione:** Verifica che l'URL sia accessibile pubblicamente

### Best Practices

1. **🕐 Rispetta i Rate Limits**
   - Aggiungi pause tra le richieste (`time.sleep(1)`)
   - Usa il sistema di retry automatico
   - Monitora i log per errori 429

2. **🌐 User Agent Appropriato**
   - Usa sempre un User Agent identificativo
   - Includi informazioni di contatto se possibile
   - Evita User Agent generici o vuoti

3. **📊 Monitoraggio**
   - Attiva il logging per debug
   - Controlla regolarmente le metriche
   - Pulisci i log vecchi periodicamente

4. **🔄 Gestione Errori**
   - Implementa sempre try/catch
   - Usa retry per errori temporanei
   - Log degli errori per analisi successive

## 📈 Metriche e Monitoring

### Visualizzazione Metriche

```python
from wayback_logger import log_session_summary

# Mostra report completo
log_session_summary()
```

### Pulizia Log

```python
from wayback_logger import clear_old_logs

# Rimuovi log più vecchi di 7 giorni
clear_old_logs(days_to_keep=7)
```

### File di Log

- **📋 Log giornalieri:** `logs/wayback_api_YYYYMMDD.log`
- **📊 Metriche:** `logs/metrics.json`
- **🔄 Rotazione automatica:** Un file per giorno

## 🤝 Contribuire

Per migliorare questo progetto:

1. **🐛 Segnala Bug:** Usa il sistema di logging per catturare errori
2. **💡 Suggerisci Funzionalità:** Apri issue con esempi d'uso
3. **📝 Migliora Documentazione:** Aggiungi esempi o chiarimenti
4. **🧪 Aggiungi Test:** Crea test per nuovi scenari

## 📚 Risorse Utili

- **📖 Documentazione waybackpy:** [GitHub Repository](https://github.com/akamhy/waybackpy)
- **🌐 Wayback Machine:** [web.archive.org](https://web.archive.org)
- **📋 CDX Server API:** [Documentazione ufficiale](https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server)
- **🔧 Internet Archive APIs:** [Documentazione completa](https://archive.org/help/wayback_api.php)

## 🏷️ Versioni e Compatibilità

- **Python:** 3.7+
- **waybackpy:** 3.0.6+
- **Dipendenze:** Vedi `requirements.txt`

## 📄 Licenza

Questo progetto è fornito come esempio educativo. Rispetta sempre i termini di servizio di Internet Archive e usa le API responsabilmente.

---

**🎉 Buon testing con Wayback Machine! 🎉**

Per domande o supporto, consulta i log dettagliati o esegui i test in modalità DEBUG per maggiori informazioni.