# 🚀 Guida Rapida - Wayback Machine API Tester

## 🎯 Avvio Immediato

### Opzione 1: Avvio con Un Click (Raccomandato)

**macOS/Linux:**
```bash
./start.sh
```

**Windows:**
```cmd
start.bat
```

### Opzione 2: Avvio Manuale

```bash
python3 start_app.py
```

## 🌐 Utilizzo dell'Interfaccia Web

1. **Apri il browser** su: http://localhost:8501
2. **Scegli una modalità:**
   - 🧙‍♂️ **Wizard** (per principianti)
   - 📊 **Dashboard** (per utenti esperti)

## 🧙‍♂️ Modalità Wizard (Consigliata per Iniziare)

1. **Attiva il Wizard** nella sidebar
2. **Inserisci un URL** (es: `example.com`)
3. **Segui i passaggi guidati:**
   - 🔍 Test Availability API
   - 📊 Esplora snapshot con CDX
   - 💾 Salva nella Wayback Machine (opzionale)

## 📊 Modalità Avanzata

### 🔍 Availability API
- Trova archivi più vecchi, recenti o vicini a una data
- Perfetto per verificare se un sito è archiviato

### 💾 Save API
- Salva nuove pagine nella Wayback Machine
- ⚠️ Usa responsabilmente per evitare spam

### 📊 CDX API
- Esplora tutti gli snapshot storici
- Filtra per periodo temporale
- Analizza pattern di archiviazione

### 📄 PDF Scanner
- Trova file PDF negli archivi
- Analizza documenti storici
- Esporta risultati in CSV

## 🛠️ Risoluzione Problemi

### Errore: "waybackpy non trovato"
```bash
python3 setup.py
```

### Errore: "Dipendenze mancanti"
```bash
pip3 install -r requirements.txt
```

### Test completo del sistema
```bash
python3 test_complete_setup.py
```

## 📋 Funzionalità Principali

- ✅ **Rate Limiting Automatico** - Rispetta i limiti API
- 📊 **Metriche in Tempo Reale** - Monitora le performance
- 🎨 **Interfaccia Moderna** - Design responsive e intuitivo
- 📈 **Visualizzazioni Avanzate** - Grafici e tabelle interattive
- 💾 **Export Dati** - Salva risultati in CSV/JSON
- 🔧 **Configurazioni Personalizzabili** - Adatta alle tue esigenze

## 🎯 Casi d'Uso Comuni

### 🔍 Ricerca Archivi Storici
1. Vai su **Availability API**
2. Inserisci l'URL del sito
3. Scegli "Più Vecchio" o "Più Recente"

### 📊 Analisi Temporale
1. Vai su **CDX API**
2. Imposta un periodo temporale
3. Analizza i grafici generati

### 📄 Ricerca PDF
1. Vai su **PDF Scanner**
2. Inserisci il dominio
3. Imposta il periodo temporale
4. Esporta i risultati

## ⚙️ Configurazioni Avanzate

### Rate Limiting
- **Default:** 15 richieste/minuto con 4s di ritardo
- **Personalizzabile** nella sezione Configurazioni

### Logging
- **Livelli:** DEBUG, INFO, WARNING, ERROR
- **File automatici** nella cartella `logs/`
- **Pulizia automatica** dei log vecchi

## 🆘 Supporto

### File di Log
I log dettagliati sono in: `logs/wayback_api_YYYYMMDD.log`

### Test di Diagnostica
```bash
python3 test_complete_setup.py
```

### Reset Completo
1. Elimina la cartella `logs/`
2. Esegui `python3 setup.py`

## 🎉 Suggerimenti per l'Uso

1. **Inizia con il Wizard** se sei nuovo alle API Wayback
2. **Usa il PDF Scanner** per trovare documenti storici
3. **Monitora le metriche** per ottimizzare l'uso
4. **Esporta i dati** per analisi offline
5. **Rispetta i rate limits** per evitare blocchi

---

**🌐 Buona esplorazione degli archivi web!**