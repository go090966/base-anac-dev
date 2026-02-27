# 🚀 Guida Pratica - Come Usare il Wayback Machine Toolkit

Una guida step-by-step con esempi concreti per utilizzare tutti i componenti del toolkit.

## 🎯 Avvio Rapido - 3 Modi Principali

### 🌐 **Opzione 1: Interfaccia Web (Raccomandato per principianti)**

```bash
# Avvio con un comando
python start_app.py
```

**Cosa succede:**
1. Si apre automaticamente il browser su http://localhost:8501
2. Vedi un'interfaccia moderna con tab per ogni funzione
3. Puoi testare subito senza configurazioni

**Primo test pratico:**
1. Vai alla tab "🔍 Availability API"
2. Inserisci: `google.com`
3. Seleziona "Più Recente"
4. Clicca "Esegui Test"
5. Vedi il risultato con link diretto all'archivio

### 🖥️ **Opzione 2: Interfaccia Console (Per utenti tecnici)**

```bash
# Avvio interfaccia interattiva
python interactive_wayback_tester.py
```

**Cosa succede:**
1. Appare un menu testuale interattivo
2. Puoi navigare con i numeri (1, 2, 3...)
3. Ogni operazione è guidata passo-passo

**Primo test pratico:**
```
📋 MENU PRINCIPALE
1. 🔍 Availability API - Trova archivi
2. 💾 Save API - Salva URL
3. 📸 CDX API - Esplora snapshot

Scegli: 1
Inserisci URL: example.com
Scegli operazione:
1. Archivio più vecchio
2. Archivio più recente  
3. Vicino a data specifica

Scegli: 2
✅ Archivio trovato: https://web.archive.org/web/20240115/https://example.com
```

### 🔧 **Opzione 3: API Fullstack (Per sviluppatori)**

```bash
# Avvio server API
cd wayback_fullstack
python setup.py
python run.py
```

**Test con curl:**
```bash
# Test Availability API
curl -X POST http://localhost:5001/api/wayback \
  -H "Content-Type: application/json" \
  -d '{
    "operation": "availability",
    "url": "https://example.com",
    "parameters": {"method": "newest"}
  }'
```

**Risposta JSON:**
```json
{
  "success": true,
  "operation": "availability",
  "data": {
    "found": true,
    "archive": {
      "url": "https://web.archive.org/web/20240115/https://example.com",
      "formatted_date": "2024-01-15 10:30:00"
    }
  }
}
```

## 📊 Esempi Pratici per Ogni Funzione

### 🔍 **1. Trovare Archivi (Availability API)**

**Caso d'uso:** Verificare se un sito è archiviato

**Via Web:**
1. Tab "Availability API"
2. URL: `github.com`
3. Metodo: "Più Vecchio"
4. Risultato: Primo archivio del 2008

**Via Console:**
```
Menu → 1 (Availability) → 1 (Più vecchio)
URL: github.com
✅ Archivio più vecchio: 2008-04-10
```

**Via API:**
```bash
curl -X POST http://localhost:5001/api/wayback \
  -H "Content-Type: application/json" \
  -d '{
    "operation": "availability",
    "url": "https://github.com",
    "parameters": {"method": "oldest"}
  }'
```

### 💾 **2. Salvare Pagine (Save API)**

**Caso d'uso:** Archiviare una pagina importante

**Via Web:**
1. Tab "Save API"
2. URL: `https://news.ycombinator.com`
3. Opzioni: ✅ Cattura tutti gli elementi
4. Clicca "Salva Pagina"
5. Attendi 10-30 secondi
6. Ottieni link all'archivio creato

**Via Console:**
```
Menu → 2 (Save API)
URL: news.ycombinator.com
Confermi il salvataggio? (y/n): y
⏳ Salvando... (può richiedere tempo)
✅ Salvato: https://web.archive.org/web/20240115123456/https://news.ycombinator.com
```

**⚠️ Importante:** Il Save API può richiedere 30+ secondi e non sempre funziona al primo tentativo.

### 📸 **3. Esplorare Snapshot (CDX API)**

**Caso d'uso:** Analizzare la storia di un sito

**Via Web:**
1. Tab "CDX API"
2. URL: `python.org`
3. Data inizio: `2020-01-01`
4. Data fine: `2023-12-31`
5. Limite: `50`
6. Clicca "Cerca Snapshot"
7. Vedi tabella con tutti gli archivi

**Via Console:**
```
Menu → 3 (CDX API)
URL: python.org
Data inizio (YYYY-MM-DD): 2020-01-01
Data fine (YYYY-MM-DD): 2023-12-31
Limite risultati: 20

📊 Trovati 20 snapshot:
2020-01-15 | https://python.org | text/html | 200
2020-02-10 | https://python.org | text/html | 200
...
```

### 📄 **4. Cercare PDF (Scanner Specializzato)**

**Caso d'uso:** Trovare documenti PDF in archivi governativi

**Via Ricerca Cartografica:**
```bash
cd "Ricerca Cartografica"
streamlit run simple_pdf_tester.py
```

1. URL: `https://www.sec.gov/*` (nota il wildcard *)
2. Periodo: Ultimo anno
3. Clicca "Cerca PDF"
4. Vedi lista di PDF con link per download

**Risultato tipico:**
```
📄 annual-report-2023.pdf (2.3 MB)
📄 quarterly-filing-q3.pdf (1.8 MB)  
📄 investor-presentation.pdf (5.1 MB)
```

## 🛠️ Configurazioni Avanzate

### ⚙️ **Personalizzare Rate Limiting**

**File:** `wayback_logger.py`
```python
# Modifica questi valori
rate_limiter = RateLimiter(
    requests_per_minute=10,  # Più conservativo
    delay_seconds=6.0        # Attesa più lunga
)
```

### 📊 **Configurare Logging**

**File:** `.env` (wayback_fullstack)
```env
LOG_LEVEL=DEBUG          # Per debug dettagliato
API_TIMEOUT=60          # Timeout più lungo
RATE_LIMIT_REQUESTS=10  # Rate limiting personalizzato
```

### 🎨 **Personalizzare Interfaccia Web**

**File:** `streamlit_app.py`
```python
# Cambia tema colori
st.set_page_config(
    page_title="Il Mio Wayback Tester",
    page_icon="🌐",
    layout="wide"
)
```

## 🔧 Risoluzione Problemi Comuni

### ❌ **Errore: "waybackpy not found"**

**Soluzione:**
```bash
# Installa dipendenze
pip install -r requirements.txt

# O setup automatico
python setup.py
```

### ❌ **Errore: "Port 5000 already in use"**

**Soluzione:**
```bash
# Cambia porta
export FLASK_PORT=5001
python app.py

# O disabilita AirPlay su macOS
# System Preferences → Sharing → AirPlay Receiver (OFF)
```

### ❌ **Timeout o Rate Limiting**

**Cosa significa:**
- Internet Archive limita le richieste
- Devi aspettare tra una richiesta e l'altra

**Soluzione:**
```bash
# Il sistema attende automaticamente
⏳ Rate limiting: attesa di 4.2s...
📊 Richiesta 12/15 nella finestra corrente
```

### ❌ **"Nessun archivio trovato"**

**Possibili cause:**
1. Il sito non è mai stato archiviato
2. URL scritto male
3. Sito troppo recente

**Soluzioni:**
1. Prova con URL diversi (es: `google.com` invece di `https://www.google.com`)
2. Usa il Save API per creare un archivio
3. Verifica che il sito esista

## 📋 Checklist per Primo Utilizzo

### ✅ **Setup Iniziale**
- [ ] Python 3.7+ installato
- [ ] Dipendenze installate (`pip install -r requirements.txt`)
- [ ] Connessione internet attiva
- [ ] Porta 8501 (Streamlit) o 5001 (Flask) libera

### ✅ **Primo Test**
- [ ] Avvia interfaccia web: `python start_app.py`
- [ ] Testa Availability con `google.com`
- [ ] Verifica che vedi il risultato
- [ ] Clicca sul link dell'archivio

### ✅ **Test Avanzati**
- [ ] Prova CDX API con range di date
- [ ] Testa Save API con URL semplice
- [ ] Esplora PDF scanner con siti governativi
- [ ] Controlla i log in `logs/`

## 🎯 Casi d'Uso Reali

### 📚 **Ricerca Accademica**
```bash
# Trova documenti PDF universitari
URL: https://www.mit.edu/*
Periodo: 2020-2023
Filtro: PDF
Risultato: Paper scientifici, tesi, presentazioni
```

### 🏛️ **Ricerca Governativa**
```bash
# Documenti ufficiali italiani
URL: https://www.governo.it/*
Periodo: Ultimo anno
Risultato: Decreti, comunicati, relazioni
```

### 📈 **Analisi Competitiva**
```bash
# Storia di un competitor
URL: competitor.com
CDX API: 2018-2024
Risultato: Evoluzione del sito, cambiamenti strategici
```

### 🔍 **Fact Checking**
```bash
# Verificare contenuti storici
URL: newssite.com/article-123
Availability: Vicino al 2020-03-15
Risultato: Versione originale dell'articolo
```

## 🚀 Prossimi Passi

1. **Inizia con l'interfaccia web** per familiarizzare
2. **Passa alla console** per operazioni ripetitive  
3. **Usa l'API** per integrazioni personalizzate
4. **Esplora il PDF scanner** per ricerche specifiche
5. **Personalizza** le configurazioni per le tue esigenze

---

**🎉 Ora sai come usare tutto il toolkit! Inizia con un test semplice e esplora le funzionalità avanzate man mano che prendi confidenza.**