# 🔍 Wayback Search Engine - Guida Completa

Un motore di ricerca full-text per archivi Wayback Machine con indicizzazione automatica e ricerca avanzata.

## 🎯 Caratteristiche Principali

### ✨ Funzionalità

- **🔍 Ricerca Full-Text**: Cerca in titoli, contenuti, meta tags, headers e link
- **📊 Indicizzazione Automatica**: Estrae e indicizza contenuti HTML automaticamente
- **🎯 Filtri Avanzati**: Filtra per dominio, data, tipo di contenuto
- **📈 Analytics**: Statistiche dettagliate su archivi e ricerche
- **🔗 Archivi Simili**: Trova contenuti correlati automaticamente
- **📥 Batch Processing**: Indicizza centinaia di archivi da CDX API
- **⚡ Performance**: SQLite FTS5 per ricerche ultra-veloci
- **🎨 Interfaccia Moderna**: UI Streamlit intuitiva e responsive

### 🏗️ Architettura

```
┌─────────────────────────────────────────┐
│     Streamlit Interface (UI)            │
│  search_interface.py                    │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│   Search Engine Core                    │
│   search_engine.py                      │
│   - Indexing                            │
│   - Full-Text Search (FTS5)             │
│   - Content Extraction                  │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│   SQLite Database                       │
│   wayback_search.db                     │
│   - archives (metadata)                 │
│   - archives_fts (full-text index)      │
│   - search_stats (analytics)            │
└─────────────────────────────────────────┘
```

## 🚀 Avvio Rapido

### Installazione

```bash
# Installa dipendenze
pip install -r requirements.txt

# Avvia il search engine
python start_search_engine.py
```

L'interfaccia sarà disponibile su: **http://localhost:8502**

### Primo Utilizzo

1. **Indicizza alcuni archivi**:
   - Vai alla tab "📥 Indicizzazione"
   - Usa "📋 Batch da CDX" per indicizzare automaticamente
   - Esempio: `python.org/*` dal 2023 ad oggi

2. **Cerca nei contenuti**:
   - Vai alla tab "🔍 Ricerca"
   - Inserisci query: `tutorial python`
   - Visualizza risultati con snippet evidenziati

## 📖 Guida Dettagliata

### 🔍 Ricerca

#### Ricerca Semplice

```
Query: machine learning
```
Cerca "machine" E "learning" in tutti i campi.

#### Operatori Avanzati

```
Query: "artificial intelligence" AND python
```
Cerca la frase esatta "artificial intelligence" insieme a "python".

```
Query: AI OR ML OR "machine learning"
```
Cerca uno qualsiasi dei termini.

```
Query: python NOT java
```
Cerca "python" ma esclude risultati con "java".

```
Query: program*
```
Cerca parole che iniziano con "program" (programming, programmer, etc.)

#### Ricerca per Campo

Modalità Avanzata permette di cercare in campi specifici:

- **title**: Solo nei titoli delle pagine
- **content**: Nel contenuto principale
- **meta_description**: Nelle meta description
- **meta_keywords**: Nelle meta keywords
- **headers**: Nelle intestazioni (h1-h6)
- **links**: Nel testo dei link

#### Filtri

- **🌐 Dominio**: Limita a un dominio specifico (es: `python.org`)
- **📅 Data**: Filtra per range temporale
- **📄 Tipo Contenuto**: HTML, PDF, testo

#### Visualizzazioni

- **📋 Lista**: Vista dettagliata con snippet
- **📊 Tabella**: Vista compatta esportabile
- **📈 Timeline**: Visualizzazione temporale

### 📥 Indicizzazione

#### Singolo Archivio

Indicizza un archivio specifico:

```
URL Archivio: https://web.archive.org/web/20230101120000/https://example.com
URL Originale: https://example.com
Timestamp: 20230101120000
```

#### Batch da CDX

Indicizza automaticamente da CDX API:

1. **URL Pattern**: `example.com/*` (usa `*` per wildcard)
2. **Date**: Seleziona range temporale
3. **Max Archivi**: Numero massimo da indicizzare (consigliato: 50-100)
4. **Ritardo**: Tempo tra richieste (consigliato: 2-3s)

**Esempio pratico**:
```
URL: python.org/downloads/*
Data inizio: 2023-01-01
Data fine: 2024-01-01
Max archivi: 100
Ritardo: 2.0s
```

Questo indicizzerà fino a 100 pagine di download di Python dal 2023.

#### Cosa Viene Indicizzato

Per ogni archivio, il sistema estrae:

- **Titolo** della pagina
- **Contenuto testuale** (senza script/style)
- **Meta tags** (description, keywords)
- **Headers** (h1-h6)
- **Link** con testo ancora
- **Metadati** (dominio, timestamp, tipo contenuto)

### 📊 Analytics

#### Statistiche Disponibili

- **Archivi Totali**: Numero di pagine indicizzate
- **Dimensione DB**: Spazio occupato
- **Top Domini**: Domini più rappresentati
- **Top Ricerche**: Query più frequenti
- **Tempo Medio**: Performance delle ricerche

#### Grafici

- **Distribuzione per Dominio**: Bar chart dei domini
- **Timeline**: Scatter plot temporale
- **Distribuzione Annuale**: Archivi per anno

## 🛠️ Uso Programmatico

### Esempio Base

```python
from search_engine import WaybackSearchEngine

# Inizializza
engine = WaybackSearchEngine()

# Indicizza un archivio
result = engine.index_archive(
    archive_url="https://web.archive.org/web/20230101/https://example.com",
    original_url="https://example.com",
    timestamp="20230101120000"
)

print(f"Status: {result['status']}")

# Cerca
results = engine.search("python tutorial", limit=10)

for r in results:
    print(f"{r['title']} - {r['archive_url']}")

# Chiudi
engine.close()
```

### Ricerca Avanzata

```python
# Cerca solo in titoli e headers
results = engine.advanced_search(
    query="machine learning",
    search_in=["title", "headers"],
    filters={
        "domain": "python.org",
        "date_from": "20230101",
        "date_to": "20231231"
    },
    limit=50
)
```

### Batch Indexing

```python
from waybackpy.cdx_api import WaybackMachineCDXServerAPI
from search_engine import batch_index_from_cdx

# Recupera da CDX
cdx = WaybackMachineCDXServerAPI(
    url="example.com/*",
    start_timestamp="20230101",
    end_timestamp="20231231",
    limit=100
)

cdx_results = []
for snapshot in cdx.snapshots():
    cdx_results.append({
        'original': snapshot.original,
        'timestamp': snapshot.datetime_timestamp.strftime("%Y%m%d%H%M%S")
    })

# Indicizza in batch
stats = batch_index_from_cdx(
    search_engine=engine,
    cdx_results=cdx_results,
    max_archives=100,
    delay=2.0
)

print(f"Successo: {stats['success']}/{stats['total']}")
```

### Archivi Simili

```python
# Trova archivi simili
similar = engine.get_similar_archives(archive_id=123, limit=5)

for arch in similar:
    print(f"{arch['title']} - {arch['domain']}")
```

### Statistiche

```python
stats = engine.get_statistics()

print(f"Archivi totali: {stats['total_archives']}")
print(f"Dimensione DB: {stats['db_size_mb']:.2f} MB")

for domain in stats['top_domains']:
    print(f"{domain['domain']}: {domain['count']} archivi")
```

## 🎯 Casi d'Uso

### 1. Ricerca Storica di Documentazione

**Scenario**: Trovare vecchie versioni di documentazione Python

```python
# Indicizza documentazione Python
engine.index_archive(
    "https://web.archive.org/web/20200101/https://docs.python.org/3/",
    "https://docs.python.org/3/",
    "20200101120000"
)

# Cerca
results = engine.search(
    "asyncio tutorial",
    filters={"domain": "docs.python.org"}
)
```

### 2. Analisi Evoluzione Siti

**Scenario**: Studiare come è cambiato un sito nel tempo

```python
# Indicizza snapshot multipli
for year in range(2015, 2024):
    timestamp = f"{year}0101120000"
    engine.index_archive(
        f"https://web.archive.org/web/{timestamp}/https://example.com",
        "https://example.com",
        timestamp
    )

# Cerca termine specifico
results = engine.search("privacy policy")
# Analizza come la privacy policy è cambiata negli anni
```

### 3. Ricerca Accademica

**Scenario**: Trovare paper e pubblicazioni archiviate

```python
# Indicizza archivi universitari
batch_index_from_cdx(
    engine,
    cdx_results_from_university_domain,
    max_archives=500
)

# Cerca paper specifici
results = engine.advanced_search(
    "quantum computing",
    search_in=["title", "content"],
    filters={"content_type": "application/pdf"}
)
```

### 4. Fact-Checking

**Scenario**: Verificare contenuti storici di articoli

```python
# Indicizza articolo in diverse date
# Cerca modifiche specifiche
results = engine.search(
    '"original statement"',
    filters={
        "domain": "newssite.com",
        "date_from": "20200101",
        "date_to": "20201231"
    }
)
```

## ⚙️ Configurazione Avanzata

### Database

Il database SQLite è creato automaticamente in `wayback_search.db`.

**Personalizza percorso**:
```python
engine = WaybackSearchEngine(db_path="/custom/path/search.db")
```

### Performance

**Ottimizzazione per grandi volumi**:

```python
# Aumenta cache SQLite
engine.conn.execute("PRAGMA cache_size = -64000")  # 64MB

# Abilita WAL mode per concorrenza
engine.conn.execute("PRAGMA journal_mode = WAL")
```

### Pulizia

```python
# Elimina archivi vecchi
engine.conn.execute("""
    DELETE FROM archives 
    WHERE indexed_at < date('now', '-1 year')
""")

# Ottimizza database
engine.conn.execute("VACUUM")
```

## 🔧 Troubleshooting

### Problema: Indicizzazione lenta

**Soluzione**:
- Aumenta il ritardo tra richieste
- Riduci il numero di archivi per batch
- Verifica connessione internet

### Problema: Risultati non trovati

**Soluzione**:
- Verifica che gli archivi siano indicizzati
- Prova query più semplici
- Controlla filtri applicati

### Problema: Database troppo grande

**Soluzione**:
```python
# Elimina archivi non necessari
engine.clear_index()

# O elimina selettivamente
engine.conn.execute("DELETE FROM archives WHERE domain = 'unwanted.com'")
engine.conn.commit()
```

### Problema: Errori di encoding

**Soluzione**:
Il sistema gestisce automaticamente encoding, ma se necessario:

```python
# Forza encoding UTF-8
response.encoding = 'utf-8'
```

## 📊 Limiti e Best Practices

### Limiti

- **Dimensione contenuto**: Max 50KB per archivio (configurabile)
- **Rate limiting**: Rispetta i limiti Wayback Machine
- **Memoria**: SQLite FTS5 richiede RAM per indici grandi

### Best Practices

1. **Indicizza gradualmente**: 50-100 archivi per volta
2. **Usa filtri**: Limita ricerche per performance
3. **Pulisci periodicamente**: Rimuovi archivi obsoleti
4. **Backup database**: Copia `wayback_search.db` regolarmente
5. **Monitora dimensioni**: Controlla crescita database

## 🚀 Prossimi Sviluppi

Funzionalità pianificate:

- [ ] Supporto PDF full-text
- [ ] Ricerca semantica con embeddings
- [ ] Export risultati in formati multipli
- [ ] API REST per integrazioni
- [ ] Clustering automatico risultati
- [ ] Suggerimenti di ricerca
- [ ] Highlighting avanzato
- [ ] Supporto multilingua

## 📞 Supporto

Per problemi o domande:

1. Controlla i log in console
2. Verifica statistiche in "📊 Stato Indicizzazione"
3. Consulta questa guida
4. Controlla il database con SQLite browser

## 🎉 Conclusione

Il Wayback Search Engine trasforma gli archivi Wayback Machine in un database ricercabile, permettendo analisi storiche, ricerca accademica e fact-checking con facilità.

**Inizia ora**:
```bash
python start_search_engine.py
```

Buona ricerca! 🔍✨
