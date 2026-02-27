# 🧙‍♂️ Guida Completa al Wizard

Benvenuto nel **Wayback Machine API Tester - Wizard Edition**! Questa è una versione completamente autonoma e portatile dell'applicazione per testare le API di Wayback Machine.

## 🚀 Avvio Rapido

### Metodo 1: Script di Avvio (Raccomandato)

**Windows:**
```cmd
run.bat
```

**macOS/Linux:**
```bash
./run.sh
```

### Metodo 2: Python Diretto
```bash
python wizard_launcher.py
```

### Metodo 3: Avvio Diretto dell'App
```bash
python wizard_launcher.py --direct
```

## 📦 Cosa Include il Wizard

Il wizard è una versione **completamente autonoma** che include:

### 🎨 Interfaccia Web Completa
- **Dashboard interattiva** con metriche in tempo reale
- **Wizard guidato** per principianti
- **Test manuali** per utenti esperti
- **Scanner PDF** per trovare documenti negli archivi
- **Analytics avanzate** con grafici e visualizzazioni
- **Export dei risultati** in CSV/JSON

### 📚 Librerie Integrate
- **waybackpy** - Libreria per le API Wayback Machine
- **Streamlit** - Framework per l'interfaccia web
- **Pandas** - Analisi e manipolazione dati
- **Plotly** - Visualizzazioni interattive
- **Sistema di logging** avanzato

### 🔧 Strumenti di Gestione
- **Setup automatico** delle dipendenze
- **Test diagnostici** per verificare il funzionamento
- **Sistema di aggiornamento** automatico
- **Backup e ripristino** delle configurazioni

## 🎯 Modalità d'Uso

### 1. 🧙‍♂️ Modalità Wizard (Principianti)

La modalità wizard ti guida passo-passo:

1. **Inserimento URL** - Inserisci l'URL da testare
2. **Test Availability** - Verifica se esistono archivi
3. **Esplorazione CDX** - Analizza tutti gli snapshot
4. **Salvataggio** (opzionale) - Crea un nuovo archivio

**Come attivare:**
- Apri l'interfaccia web
- Attiva il toggle "🧙‍♂️ Modalità Wizard" nella sidebar
- Segui le istruzioni passo-passo

### 2. 🔍 Test Manuali (Esperti)

Per utenti esperti che vogliono controllo completo:

#### Availability API
- Trova archivi più vecchi, recenti o vicini a date specifiche
- Supporta diversi formati di data
- Mostra dettagli completi degli archivi

#### Save API  
- Salva nuovi URL nella Wayback Machine
- Conferma prima del salvataggio
- Mostra informazioni su cache e timestamp

#### CDX API
- Esplora snapshot storici con filtri avanzati
- Ricerca per periodo temporale
- Analisi di pattern di archiviazione

### 3. 📄 Scanner PDF

Funzionalità speciale per trovare documenti PDF:

1. Vai alla sezione "📄 PDF Scanner"
2. Inserisci il dominio da scansionare
3. Imposta il periodo temporale
4. Avvia la scansione
5. Visualizza e esporta i risultati

### 4. 📊 Analytics

Analizza le tue sessioni di test:

- **Metriche in tempo reale** - Chiamate API, tempi di risposta, errori
- **Grafici interattivi** - Distribuzione per API, timeline degli errori
- **Report esportabili** - Salva i dati in JSON per analisi successive

## ⚙️ Configurazioni Avanzate

### Rate Limiting
Il wizard rispetta automaticamente i limiti delle API:
- **15 richieste al minuto** (limite Internet Archive)
- **4 secondi di ritardo** tra le richieste
- **Retry automatico** per errori temporanei

### Logging
Sistema di logging completo:
- **Log strutturati** con timestamp e dettagli
- **Metriche di performance** in tempo reale
- **Rotazione automatica** dei file di log
- **Pulizia periodica** dei log vecchi

### Personalizzazioni
- **User Agent** personalizzabile
- **Livelli di log** configurabili (DEBUG, INFO, WARNING, ERROR)
- **Timeout** delle richieste regolabili
- **Filtri di ricerca** avanzati per CDX

## 🛠️ Gestione e Manutenzione

### Test Diagnostici
```bash
python wizard_test.py
```

Verifica:
- ✅ Dipendenze installate
- ✅ File necessari presenti
- ✅ Configurazioni corrette
- ✅ Connettività API

### Aggiornamento
```bash
python wizard_update.py
```

Aggiorna:
- 📦 Dipendenze Python
- 📄 File dell'applicazione
- 📚 Librerie integrate
- ⚙️ Configurazioni

### Backup
Il wizard crea automaticamente backup:
- **Configurazioni** - Salvate in `backup/`
- **Log delle sessioni** - Archiviati per data
- **Risultati** - Esportabili in `results/`

## 🚨 Risoluzione Problemi

### Errore "Python non trovato"
**Soluzione:**
1. Installa Python 3.7+ da [python.org](https://python.org/downloads/)
2. Assicurati che Python sia nel PATH
3. Riavvia il terminale

### Errore "Dipendenze mancanti"
**Soluzione:**
```bash
python wizard_setup.py --force-install
```

### Errore "Rate limit raggiunto"
**Soluzione:**
- Attendi 1-2 minuti prima di riprovare
- Il wizard gestisce automaticamente i rate limit
- Verifica la connessione internet

### Errore "Streamlit non si avvia"
**Soluzione:**
1. Verifica che la porta 8501 sia libera
2. Controlla i log in `logs/`
3. Riavvia il wizard

### Performance Lente
**Ottimizzazioni:**
- Riduci il numero di risultati CDX
- Usa filtri temporali più ristretti
- Pulisci i log vecchi: `python wizard_test.py`

## 📊 Esempi Pratici

### Esempio 1: Verifica Archivio Sito Web
```
1. Avvia wizard: ./run.sh
2. Modalità Wizard: ON
3. URL: https://example.com
4. Segui il processo guidato
5. Visualizza risultati
```

### Esempio 2: Ricerca PDF Storici
```
1. Sezione: PDF Scanner
2. Dominio: university.edu
3. Periodo: 2010-2020
4. Avvia scansione
5. Esporta risultati CSV
```

### Esempio 3: Analisi Temporale
```
1. Sezione: CDX API
2. URL: https://news-site.com
3. Filtri: 2020-2023, solo HTML
4. Visualizza timeline
5. Analizza pattern
```

## 🔐 Sicurezza e Privacy

### Dati Personali
- **Nessun dato personale** viene raccolto
- **Log locali** - Tutto rimane sul tuo computer
- **User Agent** - Identificativo generico per le API

### Connessioni
- **Solo HTTPS** per le API sicure
- **Timeout configurabili** per evitare blocchi
- **Retry intelligente** per errori di rete

### Rate Limiting
- **Rispetto automatico** dei limiti API
- **Prevenzione spam** con ritardi obbligatori
- **Monitoraggio utilizzo** per evitare abusi

## 📞 Supporto

### Auto-Diagnosi
1. Esegui: `python wizard_test.py`
2. Controlla i log in `logs/`
3. Verifica la connessione internet

### File di Log
- **Posizione:** `logs/wayback_api_YYYYMMDD.log`
- **Formato:** Timestamp | Livello | Componente | Messaggio
- **Rotazione:** Un file per giorno

### Informazioni Sistema
```bash
python wizard_launcher.py
# Scegli opzione 4: "📊 Informazioni"
```

## 🎉 Suggerimenti Pro

### Efficienza
- **Usa il wizard** per imparare, poi passa ai test manuali
- **Filtra per date** per ridurre i risultati CDX
- **Esporta i risultati** per analisi offline

### Analisi
- **Combina più API** per una visione completa
- **Usa il PDF scanner** per ricerche specifiche
- **Monitora le metriche** per ottimizzare l'uso

### Automazione
- **Script personalizzati** usando le API del wizard
- **Batch processing** per più URL
- **Integrazione** con altri strumenti di analisi

---

**🧙‍♂️ Buon testing con il Wizard! 🧙‍♂️**

Per domande specifiche, consulta i log dettagliati o esegui i test diagnostici.