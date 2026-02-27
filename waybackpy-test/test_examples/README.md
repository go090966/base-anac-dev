# Wayback Machine API Test Application

Un'applicazione Streamlit completa per testare e monitorare le API di Wayback Machine con interfaccia web interattiva.

## 🚀 Caratteristiche

- **Test API Availability**: Verifica la disponibilità di URL nell'archivio Wayback Machine
- **Test API Save**: Salva nuove pagine web nell'archivio
- **Test API CDX**: Ricerca avanzata negli snapshot con filtri personalizzabili
- **Dashboard Analytics**: Visualizzazioni grafiche delle performance e statistiche
- **Logging Avanzato**: Sistema di logging completo con metriche in tempo reale
- **Interfaccia Intuitiva**: UI moderna e responsive con Streamlit

## 📋 Requisiti

- Python 3.8 o superiore
- Connessione internet attiva

## 🛠️ Installazione

### Metodo 1: Installazione Automatica (Raccomandato)

1. Scarica o clona questa cartella
2. Esegui lo script di setup:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```

### Metodo 2: Installazione Manuale

1. **Clona o scarica i file**:
   ```bash
   # Se hai git installato
   git clone <repository-url>
   cd test_examples
   
   # Oppure scarica e estrai i file manualmente
   ```

2. **Crea un ambiente virtuale** (raccomandato):
   ```bash
   python -m venv wayback_env
   
   # Su macOS/Linux:
   source wayback_env/bin/activate
   
   # Su Windows:
   wayback_env\Scripts\activate
   ```

3. **Installa le dipendenze**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Avvia l'applicazione**:
   ```bash
   streamlit run streamlit_app.py
   ```

## 🎯 Utilizzo

### Avvio dell'Applicazione

```bash
streamlit run streamlit_app.py
```

L'applicazione sarà disponibile su: `http://localhost:8501`

### Funzionalità Principali

#### 1. **Test API Availability**
- Inserisci un URL per verificare se è archiviato
- Visualizza informazioni dettagliate sugli snapshot disponibili
- Controlla timestamp e URL degli archivi

#### 2. **Test API Save**
- Salva nuove pagine web nell'archivio Wayback Machine
- Monitora lo stato del processo di archiviazione
- Ricevi conferme e link agli archivi creati

#### 3. **Test API CDX**
- Ricerca avanzata negli snapshot con filtri:
  - Range di date personalizzabile
  - Filtri per status code HTTP
  - Filtri per tipo MIME
  - Opzioni di collapse per risultati duplicati
- Visualizzazione tabellare dei risultati
- Esportazione dati in formato CSV

#### 4. **Dashboard Analytics**
- Grafici interattivi delle performance
- Statistiche sui tempi di risposta
- Monitoraggio degli errori
- Metriche di utilizzo delle API

#### 5. **Sistema di Logging**
- Log dettagliati di tutte le operazioni
- Visualizzazione in tempo reale
- Salvataggio automatico su file
- Metriche JSON per analisi avanzate

## 📊 Esempi di Utilizzo

### Test Rapido di Disponibilità
1. Vai alla sezione "🔍 Test API Availability"
2. Inserisci un URL (es: `https://www.google.com`)
3. Clicca "Testa Availability"
4. Visualizza i risultati e gli snapshot disponibili

### Archiviazione di una Nuova Pagina
1. Vai alla sezione "💾 Test API Save"
2. Inserisci l'URL da archiviare
3. Clicca "Salva nell'Archivio"
4. Monitora il progresso e ottieni il link dell'archivio

### Ricerca Avanzata
1. Vai alla sezione "📚 Test API CDX"
2. Configura i filtri desiderati:
   - URL o pattern di ricerca
   - Range di date
   - Filtri per status code o MIME type
3. Clicca "Esegui Ricerca CDX"
4. Esplora i risultati nella tabella interattiva

## 🔧 Configurazione Avanzata

### Personalizzazione del Logging
Modifica il file `wayback_logger.py` per:
- Cambiare il livello di logging
- Personalizzare il formato dei log
- Configurare rotazione dei file di log

### Ottimizzazione delle Performance
- Regola i timeout delle richieste HTTP
- Modifica i limiti di risultati per le query CDX
- Configura la cache di Streamlit

## 🐛 Risoluzione Problemi

### Errori Comuni

**Errore: "ModuleNotFoundError"**
```bash
# Assicurati che l'ambiente virtuale sia attivato
source wayback_env/bin/activate  # macOS/Linux
# wayback_env\Scripts\activate    # Windows

# Reinstalla le dipendenze
pip install -r requirements.txt
```

**Errore: "Port already in use"**
```bash
# Usa una porta diversa
streamlit run streamlit_app.py --server.port 8502
```

**Timeout delle API**
- Verifica la connessione internet
- Alcuni URL potrebbero richiedere più tempo per essere processati
- Riprova dopo qualche minuto

### Log e Debug
- I log sono salvati nella cartella `logs/`
- Controlla `wayback_api_YYYYMMDD.log` per errori dettagliati
- Usa la sezione "📊 Dashboard Analytics" per monitorare le performance

## 📝 Note Tecniche

- **Rate Limiting**: L'applicazione rispetta i limiti di rate delle API Wayback Machine
- **Timeout**: Timeout predefinito di 30 secondi per le richieste
- **Caching**: Streamlit cache i risultati per migliorare le performance
- **Logging**: Sistema di logging thread-safe per operazioni concorrenti

## 🤝 Contributi

Per contribuire al progetto:
1. Fai un fork del repository
2. Crea un branch per le tue modifiche
3. Testa accuratamente le modifiche
4. Invia una pull request

## 📄 Licenza

Questo progetto è distribuito sotto licenza MIT. Vedi il file LICENSE per dettagli.

## 🆘 Supporto

Per supporto e domande:
- Controlla la sezione "Risoluzione Problemi" sopra
- Consulta i log dell'applicazione
- Apri una issue nel repository del progetto

---

**Versione**: 1.0.0  
**Ultimo aggiornamento**: Gennaio 2025  
**Compatibilità**: Python 3.8+ | Streamlit 1.28+ | waybackpy 3.0+