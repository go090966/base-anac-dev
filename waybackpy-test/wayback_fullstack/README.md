# 🌐 Wayback Machine API - Fullstack Application

Un'applicazione web fullstack con Flask frontend e backend API parametrico unificato per interagire con Internet Archive Wayback Machine.

## 🎯 Caratteristiche

### 🖥️ **Frontend Web**
- **Interfaccia moderna** con Bootstrap 5 e Font Awesome
- **Design responsive** ottimizzato per desktop e mobile
- **Interfaccia a tab** per diverse operazioni API
- **Feedback visivo** con loading, risultati formattati e gestione errori
- **Validazione client-side** dei parametri

### 🔧 **Backend API**
- **Endpoint unificato** per tutte le operazioni Wayback Machine
- **Validazione parametri** robusta e flessibile
- **Gestione errori** strutturata con codici specifici
- **Rate limiting** automatico per rispettare i limiti API
- **Logging** completo delle operazioni

### 📊 **Operazioni Supportate**
- **Availability API** - Trova archivi più vecchi, recenti o vicini a date
- **Save API** - Salva nuove pagine nella Wayback Machine
- **CDX API** - Ricerca avanzata negli snapshot con filtri
- **PDF Scanner** - Trova file PDF negli archivi di domini

## 🚀 Installazione e Avvio

### 📦 **Setup Automatico**

```bash
# Clona o scarica il progetto
cd wayback_fullstack

# Setup automatico (raccomandato)
python setup.py

# Avvio del server
python run.py
```

### 🔧 **Setup Manuale**

```bash
# Installa dipendenze
pip install -r requirements.txt

# Crea directory necessarie
mkdir -p logs static/css static/js templates backend

# Avvia l'applicazione
python app.py
```

### 🌐 **Accesso**

- **Frontend Web:** http://localhost:5000
- **Documentazione API:** http://localhost:5000/api
- **Health Check:** http://localhost:5000/api/health

## 📋 Utilizzo

### 🖥️ **Interfaccia Web**

1. **Apri il browser** su http://localhost:5000
2. **Seleziona un'operazione** dalle tab disponibili
3. **Compila i parametri** richiesti
4. **Esegui la richiesta** e visualizza i risultati

### 🔌 **API Diretta**

```bash
# Test Availability API
curl -X POST http://localhost:5000/api/wayback \
  -H "Content-Type: application/json" \
  -d '{
    "operation": "availability",
    "url": "https://example.com",
    "parameters": {"method": "newest"}
  }'

# Test Save API
curl -X POST http://localhost:5000/api/wayback \
  -H "Content-Type: application/json" \
  -d '{
    "operation": "save",
    "url": "https://example.com",
    "parameters": {"capture_all": true}
  }'
```

## 📚 Documentazione API

### 🎯 **Endpoint Principale**

**POST** `/api/wayback`

Struttura richiesta:
```json
{
  "operation": "availability|save|cdx|pdf_scan",
  "url": "https://example.com",
  "parameters": {
    // Parametri specifici per operazione
  }
}
```

### 🔍 **Availability API**

Parametri disponibili:
- `method`: "newest", "oldest", "near" (default: "newest")
- `date`: Data target per "near" (formato YYYY-MM-DD)
- `year`, `month`, `day`: Alternativi a date per "near"

Esempio:
```json
{
  "operation": "availability",
  "url": "https://example.com",
  "parameters": {
    "method": "near",
    "date": "2020-01-01"
  }
}
```

### 💾 **Save API**

Parametri disponibili:
- `capture_all`: boolean (default: true) - Cattura CSS, JS, immagini
- `capture_outlinks`: boolean (default: false) - Cattura link esterni
- `max_tries`: integer (default: 3) - Numero massimo tentativi

### 📊 **CDX API**

Parametri disponibili:
- `start_date`, `end_date`: Range temporale (YYYY-MM-DD)
- `limit`: Numero massimo risultati (default: 100, max: 10000)
- `match_type`: "exact", "prefix", "host", "domain"
- `filters`: Array di filtri (es: ["statuscode:200"])
- `collapse`: Campo per raggruppamento

### 📄 **PDF Scanner**

Parametri disponibili:
- `start_date`, `end_date`: Range temporale per ricerca PDF
- `limit`: Numero massimo PDF (default: 100, max: 1000)

## 🏗️ Architettura

### 📁 **Struttura Progetto**

```
wayback_fullstack/
├── app.py                      # Applicazione Flask principale
├── run.py                      # Script di avvio ottimizzato
├── setup.py                    # Setup automatico ambiente
├── requirements.txt            # Dipendenze Python
├── README.md                   # Questa documentazione
├── backend/                    # Moduli backend
│   ├── __init__.py
│   ├── api_handler.py         # Gestione operazioni API
│   ├── parameter_validator.py  # Validazione parametri
│   └── response_formatter.py   # Formattazione risposte
├── templates/                  # Template HTML
│   ├── index.html             # Frontend principale
│   └── api_docs.html          # Documentazione API
├── static/                     # File statici
│   ├── css/style.css          # Stili personalizzati
│   └── js/app.js              # JavaScript frontend
└── logs/                       # File di log (auto-creata)
```

### 🔧 **Componenti Backend**

**API Handler (`api_handler.py`)**
- Gestisce tutte le operazioni Wayback Machine
- Implementa rate limiting e timeout
- Formatta risultati in struttura unificata

**Parameter Validator (`parameter_validator.py`)**
- Validazione robusta di tutti i parametri
- Schemi di validazione per ogni operazione
- Gestione errori dettagliata

**Response Formatter (`response_formatter.py`)**
- Formattazione unificata delle risposte
- Conversione timestamp in date leggibili
- Calcolo statistiche e metriche

## ⚙️ Configurazione

### 🔧 **Variabili Ambiente**

Crea un file `.env` per personalizzare:

```env
# Flask Configuration
FLASK_DEBUG=True
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# API Configuration
API_TIMEOUT=30
RATE_LIMIT_REQUESTS=15
RATE_LIMIT_WINDOW=60

# Logging
LOG_LEVEL=INFO
LOG_DIR=logs
```

### 🚦 **Rate Limiting**

Configurazioni di default:
- **15 richieste per minuto**
- **4 secondi di delay** tra richieste
- **30 secondi di timeout** per richiesta

### 📋 **Logging**

- **File giornalieri** in `logs/`
- **Livelli configurabili** (DEBUG, INFO, WARNING, ERROR)
- **Rotazione automatica** dei log

## 🔒 Sicurezza

### 🛡️ **Validazione Input**
- Validazione URL con regex
- Controllo parametri per tipo e range
- Sanitizzazione input utente

### 🚦 **Rate Limiting**
- Protezione contro spam
- Rispetto limiti Wayback Machine
- Gestione automatica retry

### 🔍 **Logging Sicurezza**
- Tracciamento tutte le richieste
- Monitoraggio errori e anomalie
- Log strutturati per analisi

## 🚀 Deployment

### 🐳 **Sviluppo**

```bash
# Modalità debug
export FLASK_DEBUG=True
python run.py
```

### 🏭 **Produzione**

```bash
# Con Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# Con variabili ambiente
export FLASK_DEBUG=False
export FLASK_HOST=0.0.0.0
export FLASK_PORT=80
python run.py
```

### 🔧 **Docker** (Opzionale)

```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "run.py"]
```

## 🧪 Testing

### ✅ **Test Manuali**

```bash
# Test health check
curl http://localhost:5000/api/health

# Test availability
curl -X POST http://localhost:5000/api/wayback \
  -H "Content-Type: application/json" \
  -d '{"operation": "availability", "url": "https://google.com", "parameters": {"method": "newest"}}'
```

### 🔍 **Debug**

- Controlla `logs/` per errori dettagliati
- Usa `FLASK_DEBUG=True` per stack trace
- Monitora console per messaggi real-time

## 🤝 Contribuire

### 🔧 **Sviluppo**

1. **Fork** del repository
2. **Crea branch** per feature: `git checkout -b feature/nome-feature`
3. **Testa** le modifiche localmente
4. **Commit** con messaggi descrittivi
5. **Push** e crea **Pull Request**

### 📋 **Linee Guida**

- Mantieni compatibilità con Python 3.7+
- Aggiungi test per nuove funzionalità
- Documenta modifiche API
- Segui PEP 8 per stile codice

## 📄 Licenza

Questo progetto è fornito come esempio educativo. Rispetta sempre i termini di servizio di Internet Archive e usa le API responsabilmente.

## 🆘 Supporto

### 🔧 **Risoluzione Problemi**

**Errore "waybackpy not found":**
```bash
pip install waybackpy
```

**Errore porta occupata:**
```bash
export FLASK_PORT=5001
python run.py
```

**Timeout API:**
- Aumenta `API_TIMEOUT` in `.env`
- Verifica connessione internet
- Controlla rate limiting

### 📞 **Contatti**

- **Issues:** Apri issue nel repository
- **Documentazione:** http://localhost:5000/api
- **Log:** Controlla `logs/` per dettagli

---

**🎉 Buon utilizzo dell'API Wayback Machine! 🎉**

Questa applicazione fornisce un'interfaccia completa e professionale per esplorare gli archivi web di Internet Archive con facilità e potenza.