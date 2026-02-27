# 📄 PDF Archive Explorer - Guida Completa

## 🎯 Panoramica

**PDF Archive Explorer** è un'applicazione specializzata per la ricerca, analisi e catalogazione di documenti PDF negli archivi storici di Internet Archive. L'applicazione è ottimizzata per ricercatori, archivisti, e professionisti che necessitano di esplorare la documentazione storica digitale.

## 🔍 Funzionalità Principali

### 1. **Ricerca Avanzata Multi-Pattern**
- **Domini e Sottodomini**: Ricerca automatica su www, docs, files, download, media, etc.
- **Protocolli Multipli**: HTTP e HTTPS automaticamente
- **Normalizzazione URL**: Gestione intelligente di formati URL diversi
- **Deduplicazione**: Rimozione automatica dei duplicati

### 2. **Filtri Temporali Precisi**
- **Range Personalizzabile**: Da 1996 (inizio Wayback Machine) ad oggi
- **Granularità Flessibile**: Anno, mese, giorno
- **Periodi Predefiniti**: 1 anno, 5 anni, 10 anni, tutto

### 3. **Analisi e Visualizzazione**
- **Timeline Interattiva**: Evoluzione temporale delle pubblicazioni PDF
- **Distribuzione per Dominio**: Identificazione dei siti più prolifici
- **Statistiche Dimensioni**: Analisi dello spazio occupato dai documenti
- **Grafici Plotly**: Visualizzazioni moderne e interattive

### 4. **Gestione Risultati Avanzata**
- **Lista Dettagliata**: Metadati completi per ogni PDF
- **Filtri Dinamici**: Per anno, dominio, dimensione
- **Ordinamento Flessibile**: Per data, dimensione, nome alfabetico
- **Export CSV**: Dati strutturati per analisi esterne

## 🚀 Guida all'Uso

### Avvio dell'Applicazione

```bash
# Metodo 1: Script automatico
./run.sh          # Linux/macOS
run.bat           # Windows

# Metodo 2: Python diretto
python wizard_launcher.py

# Metodo 3: Streamlit diretto
streamlit run pdf_archive_explorer.py
```

### Workflow di Ricerca

#### Passo 1: Configurazione Ricerca
1. **Inserisci URL/Dominio**
   - Esempi validi: `university.edu`, `company.com`, `https://docs.example.org`
   - L'applicazione normalizza automaticamente l'input

2. **Seleziona Periodo Temporale**
   - Data inizio: Quando iniziare la ricerca
   - Data fine: Quando terminare la ricerca
   - Suggerimento: Periodi più ampi = più risultati ma tempi più lunghi

3. **Imposta Limite Risultati**
   - Range: 10-1000 PDF
   - Default: 200 (bilanciamento velocità/completezza)
   - Nota: Più risultati = tempo di ricerca maggiore

#### Passo 2: Esecuzione Ricerca
1. Clicca **"🚀 Avvia Ricerca PDF"**
2. Attendi il completamento (può richiedere 2-10 minuti)
3. L'applicazione mostra il progresso in tempo reale

#### Passo 3: Analisi Risultati
1. **Metriche Principali**: Numero PDF, dimensione totale, anni coperti, domini
2. **Visualizzazioni**: Grafici temporali e di distribuzione
3. **Lista Dettagliata**: Informazioni complete per ogni PDF

#### Passo 4: Esplorazione e Export
1. **Filtra Risultati**: Per anno, dominio, dimensione
2. **Ordina Lista**: Per data, dimensione, nome
3. **Visualizza Dettagli**: Clicca su singoli PDF per info complete
4. **Esporta Dati**: Scarica CSV per analisi offline

## 📊 Casi d'Uso Specializzati

### 🎓 Ricerca Accademica

**Scenario**: Ricerca di pubblicazioni scientifiche di un'università

```
URL: mit.edu
Periodo: 2010-2023
Risultati: 500
```

**Analisi Possibili**:
- Evoluzione delle pubblicazioni nel tempo
- Dipartimenti più prolifici (sottodomini)
- Dimensione media dei documenti per anno
- Pattern stagionali di pubblicazione

**Export Utili**:
- Lista completa per bibliografia
- Timeline per presentazioni
- Statistiche per report

### 🏢 Audit Documentale Aziendale

**Scenario**: Analisi della documentazione storica di un'azienda

```
URL: company.com
Periodo: 2015-2023
Focus: docs.company.com, files.company.com
```

**Analisi Possibili**:
- Politiche di pubblicazione documentale
- Evoluzione della trasparenza aziendale
- Tipologie di documenti pubblicati
- Frequenza di aggiornamenti

### 🏛️ Ricerca Storica Istituzionale

**Scenario**: Studio dell'evoluzione documentale di istituzioni

```
URL: government.org
Periodo: 2000-2023
Focus: Documenti ufficiali e report
```

**Analisi Possibili**:
- Cambiamenti nelle politiche di trasparenza
- Evoluzione dei formati documentali
- Periodicità delle pubblicazioni ufficiali
- Correlazioni con eventi storici

### 📚 Archiviazione Digitale

**Scenario**: Catalogazione per biblioteche digitali

```
URL: library.edu
Periodo: Tutto disponibile
Focus: Completezza archiviale
```

**Obiettivi**:
- Inventario completo delle risorse digitali
- Identificazione di lacune temporali
- Pianificazione di progetti di digitalizzazione
- Creazione di metadati strutturati

## 🔧 Configurazioni Avanzate

### Rate Limiting Intelligente
- **12 richieste/minuto**: Limite conservativo per rispettare Internet Archive
- **5 secondi di ritardo**: Tra richieste consecutive
- **3 tentativi**: Per errori temporanei di rete

### Pattern di Ricerca Automatici
L'applicazione cerca automaticamente su:
- `http://domain.com/*`
- `https://domain.com/*`
- `http://www.domain.com/*`
- `https://www.domain.com/*`
- `https://docs.domain.com/*`
- `https://files.domain.com/*`
- Altri sottodomini comuni

### Filtri di Qualità
- **Dimensione minima**: 1KB (evita file corrotti)
- **Dimensione massima**: 100MB (evita file non-PDF)
- **Status code**: Solo 200 (file accessibili)
- **MIME type**: Solo application/pdf

## 📈 Interpretazione dei Risultati

### Metriche Principali

#### **Numero Totale PDF**
- Indica la prolificità documentale del dominio
- Valori tipici: 10-1000 per siti accademici, 1-100 per aziende

#### **Dimensione Totale (MB)**
- Mostra il volume di documentazione
- Utile per valutare l'impegno nella documentazione digitale

#### **Anni Coperti**
- Range temporale della documentazione
- Indica la longevità digitale dell'organizzazione

#### **Domini Coinvolti**
- Numero di sottodomini con PDF
- Mostra la distribuzione organizzativa della documentazione

### Grafici e Visualizzazioni

#### **Timeline Annuale**
- **Picchi**: Anni di maggiore attività documentale
- **Valli**: Periodi di minore produzione o problemi tecnici
- **Trend**: Crescita, stabilità o declino della documentazione

#### **Distribuzione per Dominio**
- **Concentrazione**: Pochi domini dominanti vs distribuzione uniforme
- **Specializzazione**: Domini dedicati (docs, files) vs dominio principale
- **Organizzazione**: Struttura della gestione documentale

#### **Analisi Dimensioni**
- **Dimensione media**: Tipologia di documenti (brochure vs manuali)
- **Variabilità**: Standardizzazione vs diversità documentale
- **Evoluzione**: Cambiamenti nei formati nel tempo

## 🛠️ Risoluzione Problemi

### Errori Comuni

#### **"Nessun PDF trovato"**
**Cause Possibili**:
- Dominio non ha mai pubblicato PDF
- Periodo temporale troppo ristretto
- PDF non archiviati da Internet Archive

**Soluzioni**:
- Amplia il periodo di ricerca
- Prova varianti del dominio (con/senza www)
- Verifica che il sito esista da tempo

#### **"Rate limit raggiunto"**
**Causa**: Troppe richieste in poco tempo
**Soluzione**: Attendi 2-3 minuti prima di riprovare

#### **"Errore di connessione"**
**Cause**: Problemi di rete o Internet Archive temporaneamente non disponibile
**Soluzioni**: 
- Verifica connessione internet
- Riprova dopo qualche minuto
- Riduci il numero di risultati richiesti

### Ottimizzazione Performance

#### **Per Ricerche Veloci**
- Limita risultati a 50-100
- Usa periodi temporali ristretti (1-2 anni)
- Cerca su domini specifici invece di domini generici

#### **Per Ricerche Complete**
- Aumenta risultati a 500-1000
- Usa periodi ampi (5-10 anni)
- Pianifica ricerche durante orari di minor traffico

#### **Per Analisi Approfondite**
- Esegui ricerche multiple per sottoperiodi
- Combina risultati offline
- Usa export CSV per analisi con strumenti esterni

## 📊 Export e Analisi Offline

### Formato CSV
Il file CSV esportato contiene:
- `filename`: Nome del file PDF
- `url`: URL originale del documento
- `archive_url`: Link all'archivio Wayback Machine
- `timestamp`: Data e ora di archiviazione
- `size_bytes`: Dimensione in byte
- `domain`: Dominio di origine
- `year`, `month`: Componenti temporali per analisi
- `status_code`: Codice di risposta HTTP

### Analisi con Excel/LibreOffice
1. **Importa CSV** nel foglio di calcolo
2. **Crea Pivot Table** per analisi aggregate
3. **Grafici temporali** usando colonne year/month
4. **Filtri avanzati** per sottoinsiemi di dati

### Analisi con Python/R
```python
import pandas as pd
import matplotlib.pyplot as plt

# Carica dati
df = pd.read_csv('pdf_archive_search_20241204_143022.csv')

# Analisi temporale
yearly_counts = df.groupby('year').size()
yearly_counts.plot(kind='line', title='PDF per Anno')

# Analisi dimensioni
size_mb = df['size_bytes'] / (1024*1024)
size_mb.hist(bins=20, title='Distribuzione Dimensioni PDF')
```

## 🔒 Considerazioni Etiche e Legali

### Rispetto dei Rate Limits
- L'applicazione implementa automaticamente ritardi appropriati
- Non modificare i limiti senza considerare l'impatto su Internet Archive
- Usa l'applicazione responsabilmente per ricerca legittima

### Copyright e Uso Corretto
- I PDF trovati possono essere protetti da copyright
- Usa i risultati solo per ricerca, studio, e analisi
- Rispetta i termini di servizio di Internet Archive
- Cita appropriatamente le fonti nei tuoi lavori

### Privacy e Dati Sensibili
- Alcuni PDF potrebbero contenere informazioni sensibili
- Non condividere pubblicamente liste complete senza verifica
- Rispetta la privacy delle organizzazioni studiate

## 🆘 Supporto e Assistenza

### Auto-Diagnosi
```bash
# Test completo del sistema
python wizard_test.py

# Verifica configurazione
python verify_wizard.py
```

### Log e Debug
- **File di log**: `logs/wayback_api_YYYYMMDD.log`
- **Metriche**: Visibili nella sidebar dell'applicazione
- **Cronologia**: Ricerche precedenti salvate in sessione

### Aggiornamenti
```bash
# Aggiorna l'applicazione
python wizard_update.py
```

---

**📄 Buona esplorazione degli archivi PDF! 📄**

Per domande specifiche o problemi tecnici, consulta i log dell'applicazione o esegui i test diagnostici integrati.