# 🔗 Integrazione Search Engine con App Principale

## Come Integrare il Search Engine in streamlit_app.py

Se vuoi aggiungere il search engine come tab nell'applicazione principale, segui questi passi:

### Opzione 1: Tab Separata (Raccomandato)

Aggiungi una nuova tab nell'app principale:

```python
# In streamlit_app.py, nella sezione tabs

# Importa il search engine
from search_engine import WaybackSearchEngine

# Inizializza nella sessione
if 'search_engine' not in st.session_state:
    st.session_state.search_engine = WaybackSearchEngine()

# Aggiungi tab
tab_search = st.tabs(["... altre tab ...", "🔍 Search Engine"])

with tab_search:
    st.header("🔍 Motore di Ricerca Archivi")
    
    # Query
    query = st.text_input("Cerca negli archivi indicizzati")
    
    if st.button("Cerca"):
        results = st.session_state.search_engine.search(query, limit=20)
        
        for r in results:
            st.markdown(f"### [{r['title']}]({r['archive_url']})")
            st.caption(f"{r['domain']} - {r['timestamp']}")
            if r.get('snippet'):
                st.markdown(r['snippet'], unsafe_allow_html=True)
            st.divider()
```

### Opzione 2: App Separata (Attuale)

Mantieni il search engine come app separata (già implementato):

```bash
# App principale
python start_app.py          # Porta 8501

# Search engine
python start_search_engine.py # Porta 8502
```

**Vantaggi**:
- Separazione delle responsabilità
- Performance migliori
- Più facile da mantenere
- Può girare su server diversi

### Opzione 3: Menu Sidebar

Aggiungi link nel sidebar dell'app principale:

```python
# In streamlit_app.py

st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Search Engine")
st.sidebar.markdown("""
Il motore di ricerca full-text è disponibile come app separata.

[🚀 Avvia Search Engine](http://localhost:8502)

Oppure esegui:
```bash
python start_search_engine.py
```
""")
```

## Integrazione con CDX API

Il search engine può indicizzare automaticamente risultati CDX:

```python
# In streamlit_app.py, dopo una ricerca CDX

if st.button("📥 Indicizza Risultati"):
    from search_engine import WaybackSearchEngine, batch_index_from_cdx
    
    engine = WaybackSearchEngine()
    
    # Converti risultati CDX
    cdx_results = []
    for snapshot in cdx_snapshots:  # I tuoi risultati CDX
        cdx_results.append({
            'original': snapshot.original,
            'timestamp': snapshot.datetime_timestamp.strftime("%Y%m%d%H%M%S")
        })
    
    # Indicizza
    with st.spinner("Indicizzazione in corso..."):
        stats = batch_index_from_cdx(engine, cdx_results, max_archives=50, delay=2.0)
    
    st.success(f"✅ Indicizzati {stats['success']} archivi!")
    st.info("Vai al Search Engine per cercare nei contenuti")
```

## Workflow Consigliato

### Scenario 1: Ricerca e Indicizzazione

1. **App Principale** (`streamlit_app.py`):
   - Usa CDX API per trovare archivi
   - Visualizza lista snapshot
   - Bottone "Indicizza per ricerca full-text"

2. **Search Engine** (`search_interface.py`):
   - Indicizza contenuti
   - Ricerca full-text
   - Analytics

### Scenario 2: Due App Indipendenti

1. **App Principale**: Test API, wizard, PDF scanner
2. **Search Engine**: Ricerca full-text dedicata

Vantaggi:
- Specializzazione
- Performance
- Scalabilità

## Condivisione Database

Se vuoi condividere dati tra le app:

```python
# Usa stesso database
engine = WaybackSearchEngine(db_path="shared/wayback_search.db")

# Oppure esporta/importa
# App 1: Esporta risultati
results = cdx_api.get_snapshots()
with open('snapshots.json', 'w') as f:
    json.dump(results, f)

# App 2: Importa e indicizza
with open('snapshots.json', 'r') as f:
    snapshots = json.load(f)
    # Indicizza...
```

## API REST (Futuro)

Per integrare completamente, si potrebbe creare un'API REST:

```python
# api_server.py
from flask import Flask, request, jsonify
from search_engine import WaybackSearchEngine

app = Flask(__name__)
engine = WaybackSearchEngine()

@app.route('/api/search', methods=['POST'])
def search():
    data = request.json
    results = engine.search(data['query'], limit=data.get('limit', 50))
    return jsonify(results)

@app.route('/api/index', methods=['POST'])
def index():
    data = request.json
    result = engine.index_archive(
        data['archive_url'],
        data['original_url'],
        data['timestamp']
    )
    return jsonify(result)

if __name__ == '__main__':
    app.run(port=5002)
```

Poi dall'app principale:

```python
import requests

# Cerca
response = requests.post('http://localhost:5002/api/search', 
                        json={'query': 'python', 'limit': 10})
results = response.json()
```

## Best Practices

### 1. Separazione delle Preoccupazioni

- **App Principale**: Interazione con API Wayback
- **Search Engine**: Ricerca nei contenuti indicizzati

### 2. Performance

- Non indicizzare in tempo reale durante ricerche
- Usa batch processing in background
- Cache risultati frequenti

### 3. User Experience

- Link chiari tra le app
- Workflow guidato
- Feedback visivo

### 4. Manutenzione

- Database separati per funzionalità diverse
- Backup regolari
- Monitoring dimensioni

## Esempio Completo di Integrazione

```python
# streamlit_app.py - Sezione CDX API

st.header("📸 CDX API")

url = st.text_input("URL")
if st.button("Cerca Snapshot"):
    # Recupera snapshot
    cdx = WaybackMachineCDXServerAPI(url, ...)
    snapshots = list(cdx.snapshots())
    
    # Mostra risultati
    st.write(f"Trovati {len(snapshots)} snapshot")
    
    # Opzione indicizzazione
    st.divider()
    st.subheader("🔍 Indicizza per Ricerca Full-Text")
    
    col1, col2 = st.columns(2)
    with col1:
        max_index = st.number_input("Max da indicizzare", 1, 100, 20)
    with col2:
        delay = st.slider("Ritardo (s)", 1.0, 5.0, 2.0)
    
    if st.button("📥 Indicizza Snapshot"):
        from search_engine import WaybackSearchEngine, batch_index_from_cdx
        
        engine = WaybackSearchEngine()
        
        # Prepara dati
        cdx_results = [{
            'original': s.original,
            'timestamp': s.datetime_timestamp.strftime("%Y%m%d%H%M%S")
        } for s in snapshots[:max_index]]
        
        # Progress bar
        progress = st.progress(0)
        status = st.empty()
        
        # Indicizza
        stats = {'total': 0, 'success': 0, 'errors': 0}
        for i, result in enumerate(cdx_results):
            progress.progress((i + 1) / len(cdx_results))
            status.text(f"Indicizzazione {i+1}/{len(cdx_results)}")
            
            archive_url = f"https://web.archive.org/web/{result['timestamp']}/{result['original']}"
            index_result = engine.index_archive(archive_url, result['original'], result['timestamp'])
            
            stats['total'] += 1
            if index_result['status'] == 'success':
                stats['success'] += 1
            else:
                stats['errors'] += 1
            
            time.sleep(delay)
        
        # Risultati
        st.success(f"✅ Indicizzati {stats['success']}/{stats['total']} archivi")
        
        # Link al search engine
        st.info("🔍 Vai al Search Engine per cercare nei contenuti indicizzati")
        st.markdown("[🚀 Apri Search Engine](http://localhost:8502)")
```

## Conclusione

Il search engine è progettato per essere:

1. **Autonomo**: Funziona indipendentemente
2. **Integrabile**: Può essere integrato facilmente
3. **Flessibile**: Supporta vari workflow

Scegli l'approccio che meglio si adatta alle tue esigenze!
