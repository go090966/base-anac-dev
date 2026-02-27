# 🚀 Quick Start - Wayback Search Engine

## Avvio Immediato (3 Passi)

### 1️⃣ Installa Dipendenze

```bash
pip install -r requirements.txt
```

### 2️⃣ Avvia il Search Engine

**Opzione A - Script automatico (macOS/Linux):**
```bash
./start_search.sh
```

**Opzione B - Python diretto:**
```bash
python start_search_engine.py
```

**Opzione C - Streamlit diretto:**
```bash
streamlit run search_interface.py --server.port=8502
```

### 3️⃣ Apri Browser

Vai su: **http://localhost:8502**

## 🎯 Primo Test (5 Minuti)

### Test 1: Indicizza un Archivio

1. Vai alla tab **"📥 Indicizzazione"**
2. Seleziona **"🔗 Singolo URL"**
3. Compila:
   - URL Archivio: `https://web.archive.org/web/20230101/https://example.com`
   - URL Originale: `https://example.com`
   - Timestamp: `20230101120000`
4. Clicca **"📥 Indicizza"**
5. Attendi conferma ✅

### Test 2: Cerca Contenuti

1. Vai alla tab **"🔍 Ricerca"**
2. Inserisci query: `example`
3. Clicca **"🔍 Cerca"**
4. Vedi risultati con snippet evidenziati!

### Test 3: Batch Indexing (Opzionale)

1. Tab **"📥 Indicizzazione"** → **"📋 Batch da CDX"**
2. Inserisci:
   - URL: `example.com`
   - Data inizio: 1 anno fa
   - Data fine: oggi
   - Max archivi: `10`
3. Clicca **"🚀 Avvia Indicizzazione Batch"**
4. Attendi completamento (2-3 minuti)

### Test 4: Ricerca Avanzata

1. Tab **"🔍 Ricerca"**
2. Seleziona **"🔬 Avanzata"**
3. Query: `example`
4. Cerca in: `title`, `content`
5. Filtro dominio: `example.com`
6. Clicca **"🔍 Cerca"**

## 🧪 Test Automatici

### Esegui Test Suite

```bash
python test_search_engine.py
```

Output atteso:
```
✅ Inizializzazione Database
✅ Indicizzazione
✅ Ricerca Full-Text
✅ Ricerca Avanzata
✅ Statistiche
✅ Archivi Simili
✅ Operatori FTS5
✅ Pulizia

🎯 Risultato: 8/8 test superati (100.0%)
```

### Test Specifico

```bash
# Solo test database
python test_search_engine.py --test db

# Solo test ricerca
python test_search_engine.py --test search
```

## 📚 Esempi Pratici

### Esegui Esempi Interattivi

```bash
python example_search_usage.py
```

Scegli tra:
1. Indicizzazione Base
2. Ricerca Semplice
3. Ricerca Avanzata
4. Operatori FTS5
5. Indicizzazione Batch
6. Statistiche
7. Archivi Simili
8. Caso d'Uso Pratico

## 💻 Uso da Codice

### Esempio Minimo

```python
from search_engine import WaybackSearchEngine

# Inizializza
engine = WaybackSearchEngine()

# Indicizza
result = engine.index_archive(
    archive_url="https://web.archive.org/web/20230101/https://example.com",
    original_url="https://example.com",
    timestamp="20230101120000"
)

print(f"Status: {result['status']}")

# Cerca
results = engine.search("example", limit=10)

for r in results:
    print(f"• {r['title']} - {r['archive_url']}")

# Chiudi
engine.close()
```

### Esempio con Context Manager

```python
from search_engine import WaybackSearchEngine

with WaybackSearchEngine() as engine:
    # Cerca
    results = engine.search("python tutorial")
    
    # Mostra risultati
    for r in results:
        print(f"{r['title']}")
        print(f"  {r['domain']} - {r['timestamp']}")
```

## 🎨 Funzionalità Interfaccia

### Tab Ricerca 🔍

- **Query semplice**: Cerca in tutti i campi
- **Query avanzata**: Seleziona campi specifici
- **Operatori**: AND, OR, NOT, "frase", prefix*
- **Filtri**: Dominio, data, tipo contenuto
- **Visualizzazioni**: Lista, Tabella, Timeline
- **Export**: CSV dei risultati

### Tab Indicizzazione 📥

- **Singolo URL**: Indicizza archivio specifico
- **Batch da CDX**: Indicizza automaticamente da CDX API
- **Progress bar**: Monitoraggio in tempo reale
- **Statistiche**: Successi, errori, saltati

### Tab Impostazioni ⚙️

- **Pulizia database**: Elimina tutti gli archivi
- **Statistiche**: Dimensione DB, archivi totali
- **Info**: Documentazione funzionalità

## 📊 Operatori di Ricerca

### Operatori Base

```
example                    → Cerca "example"
example domain            → Cerca "example" E "domain"
"example domain"          → Frase esatta
```

### Operatori Booleani

```
example OR test           → Uno dei due
example AND domain        → Entrambi
example NOT test          → "example" ma non "test"
```

### Operatori Avanzati

```
exam*                     → Prefix (example, examination, etc.)
title:python              → Solo nel campo title
content:"machine learning" → Frase esatta nel contenuto
```

### Combinazioni

```
(python OR java) AND tutorial
"machine learning" NOT tensorflow
program* AND (tutorial OR guide)
```

## 🔧 Troubleshooting

### Problema: Porta 8502 occupata

```bash
# Usa porta diversa
streamlit run search_interface.py --server.port=8503
```

### Problema: Dipendenze mancanti

```bash
# Reinstalla tutto
pip install --upgrade -r requirements.txt
```

### Problema: Database corrotto

```bash
# Elimina e ricrea
rm wayback_search.db
python start_search_engine.py
```

### Problema: Indicizzazione lenta

- Riduci numero archivi per batch (10-20)
- Aumenta ritardo tra richieste (3-5s)
- Verifica connessione internet

## 📖 Documentazione Completa

- **Guida Dettagliata**: [SEARCH_ENGINE_GUIDE.md](SEARCH_ENGINE_GUIDE.md)
- **README Completo**: [SEARCH_ENGINE_README.md](SEARCH_ENGINE_README.md)
- **Esempi Codice**: `example_search_usage.py`
- **Test Suite**: `test_search_engine.py`

## 🎯 Prossimi Passi

1. ✅ Completa Quick Start sopra
2. 📚 Leggi [SEARCH_ENGINE_GUIDE.md](SEARCH_ENGINE_GUIDE.md)
3. 🧪 Esegui `python example_search_usage.py`
4. 🚀 Inizia a indicizzare i tuoi archivi!
5. 🔍 Esplora ricerche avanzate

## 💡 Tips

- **Indicizza gradualmente**: 50-100 archivi per volta
- **Usa filtri**: Migliora performance e precisione
- **Salva query**: Riutilizza ricerche frequenti
- **Backup DB**: Copia `wayback_search.db` periodicamente
- **Monitora dimensioni**: Controlla crescita database

## 🆘 Supporto

Se hai problemi:

1. Controlla log in console
2. Esegui test: `python test_search_engine.py`
3. Consulta [SEARCH_ENGINE_GUIDE.md](SEARCH_ENGINE_GUIDE.md)
4. Verifica dipendenze: `pip list | grep -E "streamlit|beautifulsoup4"`

## 🎉 Pronto!

Ora hai tutto per usare il Wayback Search Engine!

```bash
# Avvia e inizia a cercare!
./start_search.sh
```

**Buona ricerca! 🔍✨**
