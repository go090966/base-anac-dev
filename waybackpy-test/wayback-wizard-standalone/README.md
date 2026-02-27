# 🧙‍♂️ Wayback Machine API Tester - Wizard Edition

Una versione completamente autonoma e portatile dell'applicazione Wayback Machine API Tester.

## 🚀 Avvio Immediato

### Windows
```cmd
run.bat
```

### macOS/Linux
```bash
./run.sh
```

### Python Diretto
```bash
python wizard_launcher.py
```

## 📦 Contenuto del Wizard

Questa cartella contiene tutto il necessario per eseguire l'applicazione:

- ✅ **Applicazione Streamlit completa**
- ✅ **Sistema di logging avanzato**
- ✅ **Libreria waybackpy integrata**
- ✅ **Script di setup automatico**
- ✅ **Configurazioni ottimizzate**
- ✅ **Test di verifica**

## 🎯 Caratteristiche

### 🔧 Setup Automatico
- Verifica automatica delle dipendenze
- Installazione guidata dei pacchetti mancanti
- Configurazione ottimale dell'ambiente

### 🌐 Interfaccia Web Completa
- Dashboard interattiva con metriche in tempo reale
- Test di tutte le API Wayback Machine
- Wizard guidato per principianti
- Scanner PDF per archivi
- Analytics avanzate

### 📊 Funzionalità Avanzate
- Rate limiting intelligente
- Sistema di logging strutturato
- Export dei risultati
- Visualizzazioni grafiche
- Gestione errori robusta

## 🛠️ Requisiti Minimi

- **Python:** 3.7 o superiore
- **RAM:** 512 MB disponibili
- **Spazio:** 100 MB liberi
- **Connessione:** Internet per le API

## 📋 Risoluzione Problemi

### Errore "Python non trovato"
```bash
# Installa Python da python.org
# Oppure usa il package manager del sistema
brew install python3  # macOS
sudo apt install python3  # Ubuntu/Debian
```

### Errore "pip non trovato"
```bash
python -m ensurepip --upgrade
```

### Errore "Dipendenze mancanti"
```bash
python wizard_setup.py --force-install
```

## 🎮 Modalità d'Uso

### 1. 🧙‍♂️ Wizard Guidato (Principianti)
- Processo step-by-step
- Spiegazioni integrate
- Test automatici

### 2. 🔍 Test Manuali (Esperti)
- Controllo completo dei parametri
- Test specifici per API
- Configurazioni avanzate

### 3. 📊 Analytics (Analisti)
- Visualizzazioni dei dati
- Export in CSV/JSON
- Report dettagliati

## 🌟 Esempi d'Uso

### Verifica Archivio di un Sito
1. Avvia il wizard
2. Inserisci l'URL del sito
3. Segui il processo guidato
4. Visualizza i risultati

### Scansione PDF
1. Vai alla sezione "PDF Scanner"
2. Inserisci il dominio
3. Imposta il periodo temporale
4. Avvia la scansione

### Salvataggio Pagina
1. Usa la sezione "Save API"
2. Inserisci l'URL da salvare
3. Conferma l'operazione
4. Ottieni il link dell'archivio

## 📞 Supporto

Per problemi o domande:
1. Controlla i log nella cartella `logs/`
2. Esegui il test diagnostico: `python wizard_test.py`
3. Consulta la documentazione completa nel README principale

## 🔄 Aggiornamenti

Per aggiornare il wizard:
```bash
python wizard_update.py
```

---

**🎉 Buon testing con Wayback Machine! 🎉**