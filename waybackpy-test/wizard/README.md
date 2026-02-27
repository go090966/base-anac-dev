# 📄 Simple PDF Explorer - Streamlit Frontend

Un frontend Streamlit semplice e intuitivo per la ricerca di documenti PDF negli archivi storici di Internet Archive.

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
# oppure per avvio diretto
python start_pdf_explorer.py
```

## 📦 Contenuto del Frontend

Questa cartella contiene un frontend Streamlit semplificato:

- ✅ **Simple PDF Explorer** - Interfaccia web pulita e intuitiva
- ✅ **Workflow lineare** - Dominio → Periodo → Ricerca → Risultati
- ✅ **Design responsive** - Funziona su desktop e mobile
- ✅ **Export immediato** - CSV con un click
- ✅ **Rate limiting sicuro** - Rispetto automatico dei limiti API
- ✅ **Zero configurazioni** - Pronto all'uso immediatamente

## 🎯 Caratteristiche Specializzate

### 🔍 Ricerca PDF Avanzata
- **Pattern multipli** - Ricerca su domini, sottodomini e percorsi
- **Filtri temporali** - Periodo personalizzabile per la ricerca
- **Normalizzazione URL** - Gestione automatica di protocolli e www
- **Deduplicazione** - Rimozione automatica dei duplicati

### 📊 Analisi e Visualizzazione
- **Timeline interattiva** - Evoluzione temporale dei PDF
- **Distribuzione per dominio** - Analisi dei siti più prolifici
- **Statistiche dimensioni** - Analisi dello spazio occupato
- **Grafici Plotly** - Visualizzazioni moderne e interattive

### 💾 Gestione Risultati
- **Lista dettagliata** - Informazioni complete per ogni PDF
- **Filtri dinamici** - Anno, dominio, dimensione
- **Ordinamento flessibile** - Per data, dimensione, nome
- **Export CSV** - Dati pronti per analisi esterne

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

## 🌟 Esempi d'Uso Specializzati

### Ricerca Accademica
1. Inserisci dominio universitario (es: mit.edu)
2. Imposta periodo di ricerca (es: 2010-2023)
3. Analizza la distribuzione temporale
4. Esporta risultati per ricerca bibliografica

### Analisi Aziendale
1. Cerca documenti di un'azienda (es: company.com)
2. Filtra per sottodomini (docs, files, media)
3. Identifica pattern di pubblicazione
4. Scarica metadati per audit documentale

### Ricerca Storica
1. Esplora archivi di istituzioni storiche
2. Analizza evoluzione della documentazione
3. Crea timeline delle pubblicazioni
4. Esporta dati per studi longitudinali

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