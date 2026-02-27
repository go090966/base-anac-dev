# Architettura Microservizi + Microfrontend

## Panoramica

La piattaforma e' stata ristrutturata da un'architettura monolitica a una basata su
microservizi (backend) e microfrontend (frontend), mantenendo il servizio legacy
attivo durante la migrazione (pattern Strangler Fig).

## Backend - Microservizi

```
pt-scraper-bfs (porta 8080/18081)  <-- Backend principale + UI, FastAPI, IPA lookup
  |
  +-- tree-service (8002)          <-- Crawling BFS, struttura trasparenza, Elasticsearch
  +-- rag-service (8090/18090)     <-- RAG chat streaming SSE, embeddings, sessioni
  +-- llm-gateway (8088)           <-- Router LLM: Groq (cloud) → Ollama (locale)
```

> **Nota**: `bilancio-service` non esiste come servizio separato. L'analisi bilancio
> (pipeline a 3 livelli) è integrata in `pt-scraper-bfs` (endpoint `/api/bilancio/dataset`).
> Il lookup IPA è anch'esso integrato in `pt-scraper-bfs` (sincronizzazione all'avvio).

### Flusso dati

1. Il browser accede a `pt-scraper-bfs` su porta 18081 (UI + API)
2. `pt-scraper-bfs` delega a `tree-service`, `rag-service`, `llm-gateway`
3. Ogni servizio ha il proprio healthcheck (`/health`)
4. L'LLM gateway gestisce il routing Groq/Ollama con fallback automatico

### Amministrazione Trasparente — Crawl → Riorganizza → Pubblica (d.lgs. 33/2013)

Requisito: la pubblicazione della struttura AT deve rispettare i dettami del d.lgs. 33/2013.
L'applicazione **non** mostra la struttura grezza del sito PA, ma la **riorganizza** secondo l'Allegato 1.

```
Crawl (tree-service)     →  Indicizzazione (transparency-nav)  →  Riorganizzazione (tabella1)  →  Pubblicazione (UI)
     │                              │                                    │
     │  visita sezione AT            │  nav docs con path_text            │  _match_tabella1()
     │  albero raw in Redis          │  bulk su Elasticsearch             │  _build_tree_tabella1_from_nav_docs()
     │                               │                                    │  schema L1/L2 Allegato 1
     └───────────────────────────────┴────────────────────────────────────┴──────────────────────────────
```

- **transparency-nav**: dati grezzi del crawl (un doc per nodo). Base per la riorganizzazione.
- **schema=tabella1**: `GET /tree/indexed?schema=tabella1` restituisce l'albero riorganizzato, non la struttura raw.

Vedi `docs/REQUISITI_AT_DLGS33.md` per i requisiti completi.

### Analisi Bilancio - Pipeline a 3 Livelli

L'analisi dei bilanci PDF della PA utilizza una pipeline ibrida a 3 livelli,
progettata per massimizzare accuratezza e resilienza:

```
           PDF
            |
            v
   [1] Parser Deterministico
       - Estrae TOTALE da righe con codici budget (E.1, U.1, U.1.01, ...)
       - Gestisce formati descrittivi ("TOTALE SPESE CORRENTI")
       - Backward scan per trovare numeri su righe separate (interruzioni pagina)
       - Aggrega singole voci per macroaggregato (U.1.xx.xx -> U.1.01)
       - Calcola U.2 per sottrazione (totale - correnti - conto terzi)
       - Calcola percentuali in Python (nessun LLM coinvolto)
       - Confidence tipica: 85%
            |
            | (se fallisce: mancano TOTALE U.1/U.2)
            v
   [2] RAG + Keyword-Filter + LLM 2-Step (documenti > 20k caratteri)
       a) RAG: crea sessione, recupera chunk finanziari via 3 query semantiche
          - "totale spese correnti personale beni servizi..."
          - "totale entrate correnti tributarie extratributarie..."
          - "spese conto capitale investimenti totale generale..."
       b) Combina testo originale + chunk RAG
       c) Preprocessing: merge righe numeri/etichette separate (PDF table fix)
       d) Keyword-filter: seleziona righe con TOTALE, codici budget, keyword
       e) Step 1 LLM: prompt semplificato per estrarre solo importi assoluti (JSON)
       f) Step 2 Python: calcola percentuali e costruisce dataset grafici
       - Confidence tipica: 70%
            |
            | (se documento < 20k caratteri)
            v
   [3] Keyword-Filter + LLM 2-Step (senza RAG)
       - Come il livello 2 ma senza il passaggio RAG
       - Per documenti piccoli che non necessitano ricerca semantica
       - Confidence tipica: 50-70%
```

#### Perche' RAG + keyword-filter (e non solo RAG o solo keyword-filter)

- **Solo RAG**: la frammentazione in chunk impedisce il calcolo dei totali aggregati.
  Il LLM riceve frammenti disconnessi e non riesce a sommare entrate/spese.
- **Solo keyword-filter**: per documenti grandi (>20k), il filtro keyword puo' perdere
  sezioni importanti sepolte nel PDF (es. spese di pagine successive).
- **Ibrido**: RAG trova le sezioni rilevanti via ricerca semantica, poi il keyword-filter
  seleziona le righe finanziarie piu' importanti dal contesto arricchito.

#### Parser deterministico: formati supportati

| Formato PDF | Esempio | Strategia |
|-------------|---------|-----------|
| Codici budget con importi | `TOTALE U.1.01 ... 19.198.704,00` | Regex diretto |
| Descrittivi senza importi | `TOTALE SPESE CORRENTI` (numeri su riga precedente) | Backward scan (fino a 25 righe) |
| Numeri + etichetta inline | `83.807.938,06 TOTALE USCITE` | Pattern search + extract |
| Multi-missione | Piu' `TOTALE U.1` per missione | Keep max (legacy regex per compatibilita') |
| Voci individuali | `U.1.01.01.002 Voci stipendiali... 22.555.000,00` | Aggregazione per macroaggregato |

## Frontend - Modular JavaScript (MFE-ready)

Il frontend attuale e' implementato come JavaScript modulare servito dall'api-gateway,
con un'architettura che emula i microfrontend tramite moduli indipendenti e un Event Bus
per la comunicazione cross-modulo.

```
pt-scraper-bfs/web/              <-- Servito su porta 18081
  |
  +-- index.html             <-- Shell: layout, sidebar, panels
  +-- js/app.js              <-- Bootstrap, inizializzazione moduli
  +-- js/events.js           <-- Event Bus (CustomEvent su window)
  +-- js/search.js           <-- Ricerca PA, selezione, card info
  +-- js/map.js              <-- Leaflet + CARTO Light/Dark + OSM + geocoding
  +-- js/tree.js             <-- TreeView con lazy loading ibrido
  +-- js/bilancio.js         <-- Chart.js (bar, pie, line, heatmap, waterfall)
  +-- js/rag.js              <-- RAG chat streaming SSE, sessioni
```

### Comunicazione cross-modulo (Event Bus)

I moduli comunicano tramite `CustomEvent` su `window`:

| Evento              | Emesso da       | Ascoltato da              |
|---------------------|-----------------|---------------------------|
| `pa:selected`       | search.js       | map.js, tree.js           |
| `tree:node-selected`| tree.js         | bilancio.js, rag.js       |
| `tree:files-loaded` | tree.js         | rag.js                    |
| `bilancio:analyze`  | tree.js         | bilancio.js               |
| `map:fly-to`        | search.js       | map.js                    |
| `rag:session-created`| rag.js         | -                         |

### TreeView - Lazy Loading Ibrido

Il TreeView implementa una strategia di caricamento a 3 fonti:

1. **Cache raw tree**: albero completo in memoria (da `/api/tree/subtree`)
2. **Endpoint `/nav/children`**: figli dinamici per nodo specifico
3. **Endpoint `/nav/search`**: ricerca file per parent_id in Elasticsearch

Quando un nodo viene espanso:
- Prima cerca i figli nella cache locale
- Se non trovati, chiama `/nav/children?node_id=...`
- Se ancora vuoto, cerca file via `/nav/search?parent_id=...`

### Mappe

- **Provider**: Leaflet 1.9.4
- **Tile layers**: CARTO Light (default), CARTO Dark, OpenStreetMap
- **Attribution**: `Leaflet | (c) OSM (c) CARTO`
- **Geocoding**: Nominatim (via cache nel gateway)

### Analisi Bilancio - Frontend

Il modulo `bilancio.js` gestisce:
- Validazione URL prima dell'analisi (errore se manca)
- Visualizzazione 8 grafici (Chart.js): spesa macro, entrate macro, corrente/capitale,
  personale, rigidita', saldo corrente, onere finanziario, KPI heatmap
- Indicatore di qualita' dati con badge colorato (good/medium/low)
- Gestione dati mancanti: messaggio "Dati insufficienti" per grafici vuoti
- Sostituzione null con 0 per Chart.js (evita assi vuoti)

## Infrastruttura

```mermaid
flowchart LR
  U[Browser] -->|HTTP :18081| BFS[pt-scraper-bfs]

  subgraph Microservizi
    BFS -->|/tree/*| TS[tree-service :8002]
    BFS -->|RAG| RAG[rag-service :8090]
    BFS -->|LLM| LLM[llm-gateway :8088]
  end

  subgraph Infrastruttura
    TS -->|crawl/fetch| C4A[crawl4ai :11235]
    TS -->|cache| R[(Redis 7)]
    TS -->|index/search| ES[(Elasticsearch 8.17)]
    RAG -->|chunk/embed/search| ES
    RAG -->|embeddings| OLL[ollama :11434]
    LLM -->|cloud| GROQ[Groq API]
    LLM -->|locale| OLL
    BFS -->|download PDF| EXT[Internet]
    BFS -->|IPA sync| CKAN[dati.gov.it]
  end

  subgraph Document Manager
    U2[Browser] -->|HTTP :4216| MF[document-manager-mf]
    MF -->|API :8081| MS[document-manager-ms]
    MS -->|rete esterna| ES
    MS -->|proxy| BFS
  end
```

### Componenti e porte

| Servizio | Porta interna | Porta host | Ruolo |
|----------|---------------|------------|-------|
| pt-scraper-bfs | 8080 | **18081** | Backend principale + UI + IPA + bilancio |
| tree-service | 8002 | 8002 | Crawl BFS, albero trasparenza |
| rag-service | 8090 | 18090 | RAG sessioni, chat streaming SSE |
| llm-gateway | 8088 | — | Router LLM (Groq/Ollama) |
| Elasticsearch | 9200 | 9200 | Storage + vector search |
| Redis | 6379 | — | Cache, code crawl |
| Ollama | 11434 | — | Embeddings locali (nomic-embed-text) |
| Crawl4AI | 11235 | 11235 | Web crawler headless |

> Le porte host sono configurabili via `.env` (`BFS_PORT`, `ES_PORT`, `RAG_PORT`, etc.).
> I servizi interni (llm-gateway, redis, ollama) non espongono porte sull'host.

## Avvio

```bash
# Copia e configura le variabili d'ambiente
cp .env.example .env
cp .llm.env.example .llm.env
# → Inserisci GROQ_API_KEY=xxx in .llm.env

# Avvia tutti i servizi (8 container)
docker compose up -d --build

# Verifica health
curl http://localhost:8002/health       # tree-service
curl http://localhost:18090/health      # rag-service
curl http://localhost:18081/            # UI
```

UI principale: http://localhost:18081

## Test E2E

```bash
cd e2e
npm install
npx playwright install
npx playwright test
```

## Dipendenza cross-stack con Document Manager

`document-manager-ms` (dal workspace radice) si connette alla rete Docker `pt-transparency_backend`
per accedere a Elasticsearch e a `pt-scraper-bfs`:

```
document-manager-ms  ──(rete esterna pt-transparency_backend)──►  elasticsearch:9200
                                                                    pt-scraper-bfs:8080
```

Variabili nel docker-compose.yml radice:
- `ELASTICSEARCH_URIS=http://pt-transparency-elasticsearch-1:9200`
- `TRANSPARENCY_SERVICE_URL=http://pt-scraper-bfs:8080`

**Avviare sempre questo stack prima di Document Manager.**

## Appendice: Indici Elasticsearch

| Indice | Scopo | Campi chiave | Ruolo nel flusso AT |
|--------|-------|--------------|---------------------|
| `transparency-nav` | Nav docs (fonte per pubblicazione) | `node_id`, `parent_id`, `root_url`, `title`, `url`, `node_kind`, `path_text`, `path_labeled` | **Fonte unica** per `GET /tree/indexed`: da qui si costruiscono sia l'albero tabella1 sia l'albero raw |
| `transparency-tree` | Indice parallelo (nodi durante crawl) | `node_id`, `parent_id`, `url`, `title`, `depth` | Scritto durante BFS; **non usato** da `tree/indexed`. Disponibile per diagnostica/analytics |
| `rag-chunks-*` | Chunk RAG per sessione | `content`, `embedding`, `session_id`, `source_url` | RAG chat, analisi documenti |

La pubblicazione AT usa `transparency-nav` + `_build_tree_tabella1_from_nav_docs()` per garantire conformità al d.lgs. 33/2013. Vedi `docs/REQUISITI_AT_DLGS33.md`.
