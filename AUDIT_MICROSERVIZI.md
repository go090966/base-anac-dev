# AUDIT COMPLETO MICROSERVIZI — Base-anac Workspace

> Generato da source code audit diretto. Ogni endpoint, dipendenza e data store è stato verificato leggendo il codice sorgente.

---

## Indice

1. [Panoramica Architetturale](#1-panoramica-architetturale)
2. [SISTEMA v1 — pt-transparency-app (produzione)](#2-sistema-v1--pt-transparency-app-produzione)
   - [2.1 pt-scraper-bfs](#21-pt-scraper-bfs)
   - [2.2 tree-service](#22-tree-service)
   - [2.3 rag-service](#23-rag-service)
   - [2.4 llm-gateway](#24-llm-gateway)
3. [SISTEMA document-manager (ANAC bridge)](#3-sistema-document-manager-anac-bridge)
   - [3.1 document-manager-ms](#31-document-manager-ms)
   - [3.2 document-manager-mf](#32-document-manager-mf)
4. [SISTEMA v2 — platform (in sviluppo)](#4-sistema-v2--platform-in-sviluppo)
   - [4.1 api-gateway](#41-api-gateway)
   - [4.2 ipa-service](#42-ipa-service)
   - [4.3 crawl-service](#43-crawl-service)
   - [4.4 cdx-service](#44-cdx-service)
   - [4.5 metadata-service](#45-metadata-service)
   - [4.6 collection-service](#46-collection-service)
   - [4.7 admin-service](#47-admin-service)
   - [4.8 tree-service (v2)](#48-tree-service-v2)
   - [4.9 search-service](#49-search-service)
   - [4.10 analysis-service](#410-analysis-service)
   - [4.11 llm-gateway (v2)](#411-llm-gateway-v2)
   - [4.12 rag-service (v2)](#412-rag-service-v2)
   - [4.13 spa-frontend](#413-spa-frontend)
5. [Infrastruttura condivisa](#5-infrastruttura-condivisa)
6. [Mappa dipendenze inter-servizio](#6-mappa-dipendenze-inter-servizio)
7. [Data Store — Indici e Schemi](#7-data-store--indici-e-schemi)
8. [Tracciabilità Requisiti Normativi](#8-tracciabilità-requisiti-normativi)
9. [Classificazione Requisiti](#9-classificazione-requisiti)

---

## 1. Panoramica Architetturale

Il workspace contiene **tre sistemi** a diversi stadi di maturità:

| Sistema | Stato | Servizi applicativi | Frontend | Infrastruttura |
|---------|-------|:-------------------:|----------|----------------|
| **pt-transparency-app** (v1) | ✅ Produzione | 4 | Embedded in pt-scraper-bfs (Jinja2 HTML) | ES 8.17, Redis 7, Ollama, Crawl4AI |
| **document-manager** (bridge ANAC) | ✅ Produzione | 1 backend + 1 frontend | Angular MF (port 4216) | ES 8.17, PostgreSQL 15 |
| **platform** (v2) | 🚧 In sviluppo | 12 + 1 SPA | Angular 17 SPA (via nginx) | ES 8.17, Redis 7, PostgreSQL 15, Ollama, Crawl4AI |

**Dominio funzionale**: Monitoraggio e analisi della sezione "Amministrazione Trasparente" dei siti web delle Pubbliche Amministrazioni italiane, come previsto dal **d.lgs. 14 marzo 2013, n. 33** e successive delibere ANAC.

---

## 2. SISTEMA v1 — pt-transparency-app (produzione)

**Docker Compose**: `pt-transparency-app/docker-compose.yml`
**Rete Docker**: `pt-transparency_backend`

### 2.1 pt-scraper-bfs

| Proprietà | Valore |
|-----------|--------|
| **Nome** | pt-scraper-bfs |
| **Porta interna** | 8080 |
| **Porta host** | 18081 |
| **Tech stack** | Python · FastAPI · Jinja2 · httpx |
| **Sorgente** | `pt-transparency-app/pt-scraper-bfs/api.py` (3136 righe) |
| **Ruolo** | Backend monolitico principale + UI HTML integrata |

#### API Endpoints (dal codice sorgente)

| Metodo | Path | Descrizione | Dipendenze |
|--------|------|-------------|------------|
| `GET` | `/trasparenza` | Pagina HTML principale (Jinja2 SPA-like) | — |
| `GET` | `/api/features` | Feature flags (`rag_enabled`) | — |
| `GET` | `/api/download?url=` | Proxy download documenti remoti | Internet |
| `GET` | `/api/administrations?q=&limit=` | Ricerca PA in indice IPA | Modulo IPA interno |
| `GET` | `/api/pas?limit=` | Lista codici PA | Modulo IPA interno |
| `GET` | `/api/administrations/{code}` | Dettaglio PA con transparency URL | Modulo IPA interno |
| `GET` | `/api/pa/{code}/transparency-url` | Discovery URL Amministrazione Trasparente | httpx, euristica DOM |
| `POST` | `/api/pa/{pa_id}/crawl` | Avvia crawl BFS di un sito AT | **tree-service** (`POST /crawl`) |
| `GET` | `/api/pa/{pa_id}/structure?url=&fresh=&schema=` | Albero AT navigabile (con fallback URL) | **tree-service** (`GET /tree/indexed`) |
| `GET` | `/api/pa/{pa_id}/files?url=&q=&limit=` | Lista file trovati | **Elasticsearch** (`transparency-nav`) |
| `GET` | `/api/pa/{pa_id}/analysis/strategic?theme=&limit=` | Analisi strategica (tema bilanci) | **Elasticsearch** + **Groq LLM** |
| `GET` | `/api/pa/{pa_id}/audit/bilanci?limit=` | Audit bilanci (alias strategic) | **Elasticsearch** + **Groq LLM** |
| `POST` | `/api/pipeline/rag/pdf` | Pipeline RAG multi-documento PDF | **Groq** diretto |
| `POST` | `/api/rag/validate-documents` | Validazione accessibilità documenti | **rag-service** |
| `POST` | `/api/rag/sessions` | Crea sessione RAG | **rag-service** |
| `GET` | `/api/rag/sessions/{session_id}/sources` | Fonti sessione RAG | **rag-service** |
| `POST` | `/api/rag/chat/{session_id}/stream` | Chat SSE streaming | **rag-service** |
| `POST` | `/api/sync` | Avvia sincronizzazione IPA | dati.gov.it CKAN |
| `GET` | `/api/sync/status` | Stato sincronizzazione IPA | — |
| `POST` | `/api/analyze` | Analisi AI documento (generale/bilancio) | **Groq** (via llm-gateway) |
| `POST` | `/api/bilanci/analysis/dataset` | Pipeline bilancio a 3 livelli | **rag-service** + **Groq** |
| `GET` | `/api/publishing/schemas` | Lista schemi JSON ANAC | Filesystem (`/publishing-schemas`) |
| `POST` | `/api/publishing/evaluate-batch` | Valutazione conformità batch vs schemi ANAC | **Groq** (con cache) |
| `POST` | `/api/publishing/extract` | Estrazione dati strutturati da documento + validazione JSON Schema | **Groq** + jsonschema |
| `POST` | `/api/publishing/upload` | Upload file + estrazione strutturata | **Groq** + jsonschema |

#### Data Store

| Store | Indice/DB | Accesso |
|-------|-----------|---------|
| **Elasticsearch** | `transparency-nav` | Read (query file per PA, full-text search) |
| **Disk cache** | `/tmp/doc_text_cache` | Read/Write (cache testo estratto da PDF) |
| **Filesystem** | `/publishing-schemas/*.json` | Read (schemi ANAC: art13, art31, art4-bis) |

#### Business Logic Chiave

1. **Pipeline bilancio a 3 livelli** (`/api/bilanci/analysis/dataset`):
   - Livello 1: Parser deterministico (regex su totali entrate/uscite)
   - Livello 2: RAG + keyword + LLM (se il parser fallisce)
   - Livello 3: Keyword + LLM fallback diretto
2. **Schema evaluation** (`/api/publishing/evaluate-batch`): valuta batch di file contro schemi ANAC con caching
3. **LLM JSON repair loop** (`/api/publishing/extract`): estrae dati strutturati, valida con JSON Schema, se fallisce fa riparare al LLM (max 3 tentativi); supporta `oneOf` variant selection
4. **IPA module** (interno): sincronizza ~22K PA da dati.gov.it CKAN, cache in memoria, discovery URL trasparenza con euristica DOM

---

### 2.2 tree-service

| Proprietà | Valore |
|-----------|--------|
| **Nome** | tree-service |
| **Porta interna** | 8002 |
| **Porta host** | 8002 |
| **Tech stack** | Python · FastAPI · httpx · BeautifulSoup · Crawl4AI client |
| **Sorgente** | `pt-transparency-app/tree-service/src/api.py` (812 righe), `crawler.py` (817 righe), `classifier.py` (579 righe), `storage.py` |
| **Ruolo** | Crawl BFS + classificazione d.lgs. 33/2013 + costruzione albero AT |

#### API Endpoints

| Metodo | Path | Descrizione | Dipendenze |
|--------|------|-------------|------------|
| `GET` | `/health` | Health check | — |
| `POST` | `/auth/login` | Autenticazione JWT | — |
| `POST` | `/crawl` | Crawl BFS via Crawl4AI → indicizza risultati | **Crawl4AI**, **Redis**, **Elasticsearch** |
| `GET` | `/tree?url=` | Albero raw da Redis | **Redis** |
| `GET` | `/tree/indexed?url=&fresh=&schema=` | **Albero AT Tabella 1** (riorganizzato per d.lgs. 33/2013) | **Elasticsearch** (`transparency-nav`), **Redis** (cache), `classifier.py` |
| `GET` | `/tree/indexed/diagnostics?url=` | Diagnostica cache/ES | **Redis**, **Elasticsearch** |
| `GET` | `/nav/search?url=&q=&size=` | Ricerca documenti nav | **Elasticsearch** (`transparency-nav`) |
| `GET` | `/files?url=&q=&limit=` | Lista file da albero Redis | **Redis** |
| `POST` | `/report` | Salva report in Redis | **Redis** |
| `GET` | `/files/status?url=&q=&limit=&refresh=` | Stato file con HEAD check HTTP | **Redis**, httpx |

#### Data Store

| Store | Indice/Chiave | Accesso |
|-------|---------------|---------|
| **Elasticsearch** | `transparency-tree` | Read/Write (nodi crawl) |
| **Elasticsearch** | `transparency-nav` | Read/Write (documenti navigazione — **sorgente primaria per classification**) |
| **Redis** | `tree:*`, `navtree:*` | Read/Write (cache albero) |
| **Redis** | `nav:last_job:*` | Read/Write (tracking ultimo job) |
| **Redis** | `filemeta:*` | Read/Write (metadata file HEAD) |
| **Redis** | `job:*:nodes` | Read/Write (nodi crawl job) |

#### Business Logic Chiave

1. **`_build_tree_tabella1()`**: riorganizza i documenti `transparency-nav` in albero L1/L2 usando `classifier.py`
2. **`classifier.py`**: dizionario `TABELLA1` con 23 sezioni L1, ciascuna con sottosezioni L2 e pattern di keyword; funzione `classify(title, url, path_text)` → `(at_code_l1, at_code_l2)`
3. **`crawler.py`**: BFS con httpx + Crawl4AI per siti JS-heavy; estrae metadata (anchor_text, aria_label, context_text); file detection con HEAD probe

---

### 2.3 rag-service

| Proprietà | Valore |
|-----------|--------|
| **Nome** | rag-service |
| **Porta interna** | 8090 |
| **Porta host** | 18090 |
| **Tech stack** | Python · FastAPI · pypdf · httpx · sse-starlette |
| **Sorgente** | `pt-transparency-app/rag-service/server.py` (1319 righe) |
| **Ruolo** | RAG: download, chunk, embed, retrieve, generate con source validation |

#### API Endpoints

| Metodo | Path | Descrizione | Dipendenze |
|--------|------|-------------|------------|
| `GET` | `/health` | Health check | — |
| `POST` | `/v1/rag/validate-documents` | Pre-validazione accessibilità documenti | httpx |
| `POST` | `/v1/rag/sessions` | Crea sessione: download + chunk + embed + index | **Elasticsearch**, **Embeddings API** (Ollama nomic-embed-text) |
| `GET` | `/v1/rag/sessions/{session_id}/sources` | Lista fonti sessione | **Elasticsearch** (`rag-chunks`) |
| `POST` | `/v1/rag/sessions/{session_id}/retrieve` | Solo retrieval (no LLM) | **Elasticsearch** (`rag-chunks`), **Embeddings API** |
| `POST` | `/v1/rag/chat/{session_id}/stream` | Chat SSE con source validation | **Elasticsearch**, **Embeddings API**, **Groq API** |

#### Data Store

| Store | Indice | Accesso |
|-------|--------|---------|
| **Elasticsearch** | `rag-chunks` | Read/Write (dense_vector cosine + BM25 text) |

#### Business Logic Chiave

1. **Hybrid retrieval**: kNN (dense_vector cosine similarity) + BM25 (text) + RRF fusion + lexical scoring
2. **Source validation**: post-processing LLM answer — sostituisce numeri non verificabili nelle fonti con "Dato non disponibile"
3. **Document extraction**: PDF (pypdf), HTML (parsing), plain text — chunk con overlap configurabile
4. **Embedding**: via API OpenAI-compatible (tipicamente Ollama `nomic-embed-text`)

---

### 2.4 llm-gateway

| Proprietà | Valore |
|-----------|--------|
| **Nome** | llm-gateway |
| **Porta interna** | 8088 |
| **Porta host** | — (solo interna) |
| **Tech stack** | Python · FastAPI · httpx |
| **Sorgente** | `pt-transparency-app/llm-gateway/server.py` (483 righe) |
| **Ruolo** | Router intelligente Ollama ↔ Groq con circuit breaker |

#### API Endpoints

| Metodo | Path | Descrizione | Dipendenze |
|--------|------|-------------|------------|
| `GET` | `/health` | Health con stato upstream Ollama + Groq | **Ollama**, **Groq** |
| `GET` | `/metrics` | Metriche Prometheus-format | — |
| `POST` | `/v1/chat/completions` | Chat completions OpenAI-compatible con routing | **Ollama** / **Groq** |

#### Business Logic Chiave

1. **Smart routing**: scelta provider basata su `prefer_groq` mode, con fallback automatico
2. **Circuit breaker**: disabilita provider dopo N fallimenti consecutivi
3. **Sensitive content detection**: regex per email, IBAN, CF, telefoni → forza instradamento locale (Ollama)
4. **Compliance routing**: group-based (es. `compliance` → force local)
5. **Health probing loop**: verifica periodica stato dei provider upstream

---

## 3. SISTEMA document-manager (ANAC bridge)

**Docker Compose**: `docker-compose.yml` (root)
**Rete Docker**: `document-manager-network` + `pt-transparency_backend` (external)

### 3.1 document-manager-ms

| Proprietà | Valore |
|-----------|--------|
| **Nome** | document-manager-ms |
| **Porta** | 8081:8081 |
| **Tech stack** | Java 17 · Spring Boot · Spring Data JPA · Elasticsearch Java Client |
| **Sorgente** | `document-manager-ms/src/main/java/` (5 controller, service layer, model) |
| **Ruolo** | API layer ANAC: CRUD documenti + proxy trasparenza + browser ES generico |

#### API Endpoints (5 Controller)

**DocumentoController** (`/api/v1/documenti`):

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/v1/documenti` | Lista tutti i documenti |
| `GET` | `/api/v1/documenti/{id}` | Dettaglio documento |
| `POST` | `/api/v1/documenti` | Crea documento |
| `PUT` | `/api/v1/documenti/{id}` | Aggiorna documento |
| `DELETE` | `/api/v1/documenti/{id}` | Elimina documento |
| `GET` | `/api/v1/documenti/search/by-stato?stato=` | Cerca per stato |
| `GET` | `/api/v1/documenti/search/by-categoria?categoria=` | Cerca per categoria |
| `GET` | `/api/v1/documenti/search/by-titolo?titolo=` | Cerca per titolo |

**ElasticsearchController** (`/api/v1/elasticsearch`):

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/v1/elasticsearch/search?query=` | Full-text search multi-indice |
| `GET` | `/api/v1/elasticsearch/search/by-titolo?titolo=` | Cerca per titolo |
| `GET` | `/api/v1/elasticsearch/search/by-descrizione?descrizione=` | Cerca per descrizione |
| `GET` | `/api/v1/elasticsearch/search/by-autore?autore=` | Cerca per autore |
| `GET` | `/api/v1/elasticsearch/search/by-categoria?categoria=` | Cerca per categoria |
| `GET` | `/api/v1/elasticsearch/search/by-stato?stato=` | Cerca per stato |
| `POST` | `/api/v1/elasticsearch/search/advanced` | Ricerca avanzata (multi-campo) |
| `POST` | `/api/v1/elasticsearch/reindex` | Reindexing completo |
| `GET` | `/api/v1/elasticsearch/indices` | Lista indici ES |
| `GET` | `/api/v1/elasticsearch/mapping/{index}` | Mapping indice |
| `GET` | `/api/v1/elasticsearch/fields/{index}` | Campi indice |
| `GET` | `/api/v1/elasticsearch/stats/{index}` | Statistiche indice |
| `GET` | `/api/v1/elasticsearch/metadata/{index}` | Metadata indice |
| `GET` | `/api/v1/elasticsearch/type/{index}` | Tipo indice |

**ExternalDocumentController** (`/api/v1/external-documents`):

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/v1/external-documents/search?index=&query=&size=` | Cerca documenti in indici esterni (transparency-nav, ecc.) |
| `GET` | `/api/v1/external-documents/browse?index=&size=&from=` | Browse paginato |
| `POST` | `/api/v1/external-documents/{index}/{id}/metadata` | Aggiorna metadata documento esterno |
| `GET` | `/api/v1/external-documents/editable-fields?index=` | Campi editabili per indice |
| `GET` | `/api/v1/external-documents/display-fields?index=` | Campi visualizzabili per indice |

**TransparencyProxyController** (`/api/v1/transparency/*`):

| Metodo | Path proxy | Proxied to (pt-scraper-bfs) |
|--------|-----------|----------------------------|
| `GET` | `/api/v1/transparency/administrations?q=&limit=` | `GET /api/administrations` |
| `GET` | `/api/v1/transparency/pas?limit=` | `GET /api/pas` |
| `GET` | `/api/v1/transparency/administrations/{code}` | `GET /api/administrations/{code}` |
| `GET` | `/api/v1/transparency/pa/{code}/transparency-url` | `GET /api/pa/{code}/transparency-url` |
| `POST` | `/api/v1/transparency/pa/{id}/crawl` | `POST /api/pa/{id}/crawl` (5min timeout) |
| `GET` | `/api/v1/transparency/pa/{id}/structure?url=&fresh=&schema=` | `GET /api/pa/{id}/structure` |
| `GET` | `/api/v1/transparency/pa/{id}/files?url=&q=&limit=` | `GET /api/pa/{id}/files` |
| `GET` | `/api/v1/transparency/pa/{id}/analysis/strategic?theme=&limit=` | `GET /api/pa/{id}/analysis/strategic` |
| `POST` | `/api/v1/transparency/analyze` | `POST /api/analyze` (5min timeout) |
| `POST` | `/api/v1/transparency/rag/validate-documents` | `POST /api/rag/validate-documents` |
| `POST` | `/api/v1/transparency/rag/sessions` | `POST /api/rag/sessions` |
| `GET` | `/api/v1/transparency/rag/sessions/{id}/sources` | `GET /api/rag/sessions/{id}/sources` |
| `POST` | `/api/v1/transparency/rag/chat/{id}/stream` | `POST /api/rag/chat/{id}/stream` (5min) |
| `GET` | `/api/v1/transparency/publishing/schemas` | `GET /api/publishing/schemas` |
| `POST` | `/api/v1/transparency/publishing/evaluate-batch` | `POST /api/publishing/evaluate-batch` (5min) |
| `POST` | `/api/v1/transparency/publishing/extract` | `POST /api/publishing/extract` (5min) |
| `POST` | `/api/v1/transparency/publishing/upload` | `POST /api/publishing/upload` (5min) |
| `POST` | `/api/v1/transparency/sync` | `POST /api/sync` |
| `GET` | `/api/v1/transparency/sync/status` | `GET /api/sync/status` |
| `GET` | `/api/v1/transparency/features` | `GET /api/features` |
| `GET` | `/api/v1/transparency/download?url=` | `GET /api/download?url=` |

**ElasticsearchRepositoryController** (`/api/elasticsearch/repositories`):

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/elasticsearch/repositories/indices` | Lista tutti gli indici ES |
| `GET` | `/api/elasticsearch/repositories/indices/{index}` | Dettagli indice |
| `GET` | `/api/elasticsearch/repositories/indices/{index}/mapping` | Mapping indice |
| `GET` | `/api/elasticsearch/repositories/indices/{index}/settings` | Settings indice |
| `GET` | `/api/elasticsearch/repositories/indices/{index}/search?query=&size=` | Cerca in indice specifico |
| `GET` | `/api/elasticsearch/repositories/indices/{index}/documents?from=&size=` | Browse documenti indice |

#### Data Store

| Store | Accesso |
|-------|---------|
| **Elasticsearch** (porta 29200 host) | Read/Write su tutti gli indici (CRUD documenti, external documents) |
| **PostgreSQL** (`documentdb`) | Read/Write (DocumentoRepository JPA) |
| pt-scraper-bfs (via HTTP proxy) | Proxy pass (rete `pt-transparency_backend`) |

---

### 3.2 document-manager-mf

| Proprietà | Valore |
|-----------|--------|
| **Nome** | document-manager-mf |
| **Porta** | 4216:8080 (nginx) |
| **Tech stack** | Angular 14+ · TypeScript · Bootstrap 5 · Chart.js · Leaflet |
| **Sorgente** | `document-manager-mf/src/app/` |
| **Ruolo** | Microfrontend ANAC: interfaccia completa per analisi trasparenza PA |

#### Componenti (12)

| Componente | Sorgente (righe) | Funzionalità |
|------------|:----------------:|-------------|
| **transparency-search** | 1142 | Ricerca PA, visualizzazione albero AT, preview file, crawl, sync IPA, analisi AI, RAG, schema eval, bilancio, mappa Leaflet |
| **rag-chat** | 859 | Chat RAG con tree navigation, selezione file (max 3), sessione, preset questions, SSE streaming |
| **analysis** | 899 | Analisi compliance d.lgs. 33/2013 per sezione, schema evaluation batch, bilancio analysis, strategic analysis |
| **transparency-structure** | 432 | Vista struttura AT con coverage d.lgs. 33/2013 (coveredCount/totalSections), schema evaluation per sezione |
| **documento-list** | — | Lista documenti interni (CRUD) |
| **documento-form** | — | Form creazione/modifica documento |
| **documento-detail** | — | Dettaglio documento interno |
| **external-document-list** | — | Lista documenti da indici ES esterni (transparency-nav, ecc.) |
| **external-document-detail** | — | Dettaglio documento esterno |
| **external-document-edit** | — | Editing metadati documento esterno |
| **index-selector** | — | Selezione indice ES per browsing |
| **index-info-display** | — | Visualizzazione info/mapping/stats indice ES |

#### Servizio core: `TransparencyService`

Tutte le chiamate API passano attraverso `document-manager-ms` (`/api/v1/transparency/*`).

---

## 4. SISTEMA v2 — platform (in sviluppo)

**Docker Compose**: `platform/docker-compose.yml`
**Stato**: scaffolding con codice funzionante per tutti i servizi
**Accesso**: unico punto di ingresso via API Gateway nginx (porta 80)

### 4.1 api-gateway

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 80 (unica esposta) |
| **Tech stack** | nginx:alpine |
| **Sorgente** | `platform/api-gateway/nginx.conf` |
| **Ruolo** | Reverse proxy + routing per tutti i microservizi |

#### Routing Map

| Path prefix | Upstream | Porta interna |
|-------------|----------|:-------------:|
| `/` | spa-frontend | 4200 |
| `/api/ipa/` | ipa-service | 8001 |
| `/api/crawl/` | crawl-service | 8002 |
| `/api/cdx/` | cdx-service | 8003 |
| `/api/metadata/` | metadata-service | 8004 |
| `/api/collections/` | collection-service | 8005 |
| `/api/admin/` | admin-service | 8006 |
| `/api/rag/` | rag-service | 8007 |
| `/api/llm/` | llm-gateway | 8008 |
| `/api/tree/` | tree-service | 8009 |
| `/api/search/` | search-service | 8010 |
| `/api/analysis/` | analysis-service | 8011 |

Nota: SSE supportato per `/api/rag/` (proxy_buffering off, chunked_transfer_encoding off).

---

### 4.2 ipa-service

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8001 |
| **Tech stack** | Python · FastAPI |
| **Sorgente** | `platform/ipa-service/src/main.py` (75 righe) |
| **Origine** | Estratto da `pt-scraper-bfs/ipa.py` |
| **DB** | Redis (/1) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/health` | Health + count PA |
| `GET` | `/administrations?q=&limit=` | Ricerca PA |
| `GET` | `/pas?limit=` | Lista codici PA |
| `GET` | `/administrations/{code}` | Dettaglio PA (con auto-discover transparency URL) |
| `GET` | `/pa/{code}/transparency-url` | Discovery URL trasparenza |
| `POST` | `/sync` | Avvia sincronizzazione IPA |
| `GET` | `/sync/status` | Stato sync |

---

### 4.3 crawl-service

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8002 |
| **Tech stack** | Python · FastAPI |
| **Sorgente** | `platform/crawl-service/src/main.py` (64 righe) |
| **Origine** | Estratto da `tree-service/src/crawler.py` |
| **DB** | Redis (/2) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/crawl/health` | Health check |
| `POST` | `/api/crawl` | Crawl BFS live → lista URL entries |

---

### 4.4 cdx-service

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8003 |
| **Tech stack** | Python · FastAPI |
| **Sorgente** | `platform/cdx-service/src/main.py` (67 righe) |
| **Origine** | Estratto da `wayback_fullstack/backend/api_handler.py` |
| **DB** | Nessuno (stateless) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/health` | Health + rate limiter stats |
| `POST` | `/api/discover` | Discovery URL archiviati via CDX API (con rate limiter, filtri MIME, date) |
| `GET` | `/api/availability?url=` | Verifica disponibilità su Wayback Machine |
| `GET` | `/api/snapshots?url=&limit=` | Lista snapshot temporali |

---

### 4.5 metadata-service

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8004 |
| **Tech stack** | Python · FastAPI · pypdf · openpyxl · python-docx |
| **Sorgente** | `platform/metadata-service/src/main.py` (87 righe) |
| **DB** | Nessuno (stateless) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/enrich/http` | Batch HTTP HEAD metadata extraction |
| `POST` | `/api/enrich/file` | Batch file-internal metadata extraction (PDF, DOCX, XLSX, PPTX, CSV, XML, JSON) |
| `POST` | `/api/extract-single` | Single URL: HTTP + file metadata completi |
| `GET` | `/api/supported-types` | Lista MIME types supportati |

---

### 4.6 collection-service

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8005 |
| **Tech stack** | Python · FastAPI · Elasticsearch · PostgreSQL |
| **Sorgente** | `platform/collection-service/src/main.py` (343 righe) |
| **Ruolo** | **Orchestratore centrale** — CRUD collezioni + orchestration discover/enrich/classify |
| **DB** | Elasticsearch (`url-collections`, `url-entries`), PostgreSQL (`jobs`), Redis (/3) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/collections/health` | Health check |
| **CRUD Collezioni** | | |
| `POST` | `/api/collections` | Crea collezione |
| `GET` | `/api/collections?q=&source=&status=&page=&size=` | Lista con filtri e paginazione |
| `GET` | `/api/collections/{id}` | Dettaglio con stats |
| `PUT` | `/api/collections/{id}` | Aggiorna collezione |
| `DELETE` | `/api/collections/{id}` | Elimina (+ tutte le entries) |
| **URL Entries** | | |
| `GET` | `/api/collections/{id}/entries?q=&kind=&extension=&at_section_l1=&page=&size=&sort=` | Lista entries filtrate |
| `GET` | `/api/collections/{id}/entries/{entry_id}` | Dettaglio entry |
| `DELETE` | `/api/collections/{id}/entries/{entry_id}` | Elimina entry |
| **Batch** | | |
| `POST` | `/api/collections/{id}/entries/bulk-tag` | Tag batch su entries selezionate |
| `POST` | `/api/collections/{id}/entries/bulk-delete` | Delete batch |
| **Orchestrazione** | | |
| `POST` | `/api/collections/{id}/discover` | Avvia discovery CDX/live (async, saga pattern) |
| `POST` | `/api/collections/{id}/enrich?level=http\|full` | Avvia enrichment metadata (async) |
| `POST` | `/api/collections/{id}/classify` | Avvia classificazione d.lgs. 33/2013 (async) |
| **Merge** | | |
| `POST` | `/api/collections/{id}/merge?source_ids=&strategy=` | Merge entries da altre collezioni (prefer_live/prefer_cdx/union) |
| **Tree** | | |
| `GET` | `/api/collections/{id}/tree` | Albero AT dalla collezione |
| **Stats** | | |
| `GET` | `/api/collections/{id}/stats` | Statistiche aggregati |
| **Jobs** | | |
| `GET` | `/api/collections/jobs?limit=` | Tutti i job recenti |
| `GET` | `/api/collections/{id}/jobs?limit=` | Job di una collezione |
| `GET` | `/api/collections/jobs/{job_id}` | Dettaglio job |
| **Export** | | |
| `GET` | `/api/collections/{id}/export?format=json\|csv` | Export entries (JSON o CSV) |

#### Dipendenze inter-servizio
- **cdx-service** (discover CDX)
- **crawl-service** (discover live)
- **metadata-service** (enrich HTTP/file)
- **tree-service** (classify, build-tree)

---

### 4.7 admin-service

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8006 |
| **Tech stack** | Python · FastAPI · asyncpg · Elasticsearch |
| **Sorgente** | `platform/admin-service/src/main.py` (351 righe) |
| **DB** | Elasticsearch (`admin-config`), PostgreSQL (`audit_log`) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/admin/health` | Health check |
| `GET` | `/api/admin/health/services` | Health aggregato di tutti i microservizi (con response_time_ms) |
| **Tabella 1** | | |
| `GET` | `/api/admin/tabella1` | Tabella 1 completa (sezioni d.lgs. 33/2013) |
| `PUT` | `/api/admin/tabella1` | Aggiorna Tabella 1 (con audit log) |
| **Config** | | |
| `GET` | `/api/admin/config` | Lista configurazioni |
| `GET` | `/api/admin/config/{key}` | Ottieni config per chiave |
| `PUT` | `/api/admin/config/{key}` | Imposta config |
| **Templates** | | |
| `GET` | `/api/admin/templates` | Lista template metadati |
| `POST` | `/api/admin/templates` | Crea template |
| `DELETE` | `/api/admin/templates/{id}` | Elimina template |
| **Audit** | | |
| `GET` | `/api/admin/audit?action=&resource=&page=&size=` | Lista audit log (da PostgreSQL) |
| `POST` | `/api/admin/audit` | Crea entry audit |

#### Business Logic Chiave
- **Seed Tabella 1**: all'avvio, se non esiste in ES, inserisce le 49 sezioni (19 L1 + 30 L2) d.lgs. 33/2013
- **Health aggregation**: verifica stato di 6 microservizi + Elasticsearch con timing

---

### 4.8 tree-service (v2)

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8009 |
| **Tech stack** | Python · FastAPI |
| **Sorgente** | `platform/tree-service/src/main.py` (96 righe) |
| **Origine** | Evoluto dal v1, **senza crawler** (ora in crawl-service) |
| **DB** | Nessuno (stateless — legge schema da admin-service) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/tree/health` | Health check |
| `POST` | `/api/tree/classify` | Classifica batch di URL entries (Tabella 1) |
| `POST` | `/api/tree/build-tree` | Costruisce albero AT da entries classificate |
| `GET` | `/api/tree/tabella1` | Struttura Tabella 1 di reference (sezioni + keyword) |

---

### 4.9 search-service

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8010 |
| **Tech stack** | Java 17 · Spring Boot · Elasticsearch |
| **Sorgente** | `platform/search-service/src/main/java/it/anac/search/controller/SearchController.java` |
| **DB** | Elasticsearch (read-only su `url-entries`, `url-collections`) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/entries` | Ricerca cross-collection URL entries (full-text, filtri, paginazione) |
| `GET` | `/entries?q=&collectionIds=&extension=&atSectionL1=&page=&size=` | Ricerca GET semplificata |
| `GET` | `/suggest?prefix=&limit=` | Auto-complete suggestions |
| `GET` | `/collections?q=&page=&size=` | Ricerca collezioni |

---

### 4.10 analysis-service

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8011 |
| **Tech stack** | Python · FastAPI · httpx |
| **Sorgente** | `platform/analysis-service/src/main.py` (281 righe) |
| **Dipendenze** | collection-service (fetch entries), llm-gateway (AI summary) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/analysis/health` | Health check |
| `POST` | `/api/analysis/compliance` | Analisi compliance d.lgs. 33/2013 (19 sezioni obbligatorie, coverage %) |
| `POST` | `/api/analysis/bilancio` | Analisi documenti bilancio (keyword search, copertura anni recenti) |
| `POST` | `/api/analysis/schema-eval` | Valutazione schema: classificazione %, metadati HTTP %, file %, diversità formati, dimensione |
| `POST` | `/api/analysis/ai-summary` | Riassunto AI della collezione via LLM gateway |

#### Business Logic Chiave
- **Compliance check**: confronta sezioni classificate vs 19 sezioni obbligatorie d.lgs. 33/2013
- **Bilancio completeness**: verifica copertura degli ultimi 5 anni
- **Schema scoring**: score 0-100 con penalità progressive per classificazione bassa, metadati mancanti, poca diversità formati

---

### 4.11 llm-gateway (v2)

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8008 |
| **Tech stack** | Python · FastAPI · httpx |
| **Sorgente** | `platform/llm-gateway/src/main.py` (275 righe) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/llm/health` | Health + stato provider |
| `GET` | `/api/llm/models` | Lista modelli (Ollama + Groq) |
| `POST` | `/api/llm/generate` | Single prompt → risposta (auto-select provider) |
| `POST` | `/api/llm/chat` | Chat multi-turn (auto-select provider) |

---

### 4.12 rag-service (v2)

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 8007 |
| **Tech stack** | Python · FastAPI · Elasticsearch · sse-starlette |
| **Sorgente** | `platform/rag-service/src/main.py` (257 righe) |
| **DB** | Elasticsearch (`url-entries` per retrieval) |

#### API Endpoints

| Metodo | Path | Descrizione |
|--------|------|-------------|
| `GET` | `/api/rag/health` | Health check |
| `POST` | `/api/rag/chat` | Chat RAG (retrieval da url-entries + LLM via llm-gateway) con supporto SSE streaming |
| `POST` | `/api/rag/retrieve` | Solo retrieval (debug) |

#### Differenze dal v1:
- Retrieval su indice `url-entries` (multi_match su filename, URL, sezione AT, title, keywords)
- Non gestisce sessioni/chunking (files già indicizzati da collection-service)
- LLM via llm-gateway v2 (`/api/llm/chat`)

---

### 4.13 spa-frontend

| Proprietà | Valore |
|-----------|--------|
| **Porta** | 4200 (interna, proxied via gateway :80) |
| **Tech stack** | Angular 17 · standalone components · lazy loading |
| **Ruolo** | SPA unica per utenti e admin |

#### Feature Modules

| Area | Route | Pagine |
|------|-------|--------|
| **Dashboard** | `/dashboard` | Dashboard con metriche, ricerca rapida PA |
| **Collezioni** | `/collections` | List, Wizard (4 step), Detail (tabs: URL List, Albero AT, Stats, Timeline, RAG Chat), URL Detail |
| **Esplora PA** | `/explore` | PA Explorer, PA Detail |
| **Ricerca** | `/search` | Global Search cross-collection |
| **Admin** | `/admin` | Overview, Gestione Collezioni, Gestione Metadati, Classificazione AT, Job Monitor, Audit Log, System |

#### Servizi Angular (1 per microservizio)
`ipa.service.ts`, `cdx.service.ts`, `collection.service.ts`, `metadata.service.ts`, `search.service.ts`, `admin.service.ts`, `tree.service.ts`, `rag.service.ts`, `analysis.service.ts`

---

## 5. Infrastruttura condivisa

| Componente | Immagine | v1 Porta | v2 Porta | Uso |
|------------|----------|:--------:|:--------:|-----|
| **Elasticsearch** | 8.17.0 | 9200 | 9200 (dev) | Indici dati, full-text search, vector search (v1) |
| **Redis** | 7-alpine | 6379 | 6379 | Cache, code BFS, tree cache, file metadata, IPA cache |
| **PostgreSQL** | 15-alpine | 5433 (dm) | 5432 | Audit log, jobs (v2); documenti CRUD (dm) |
| **Ollama** | latest | 11434 | 11434 | LLM locali (llama3.2, nomic-embed-text) |
| **Crawl4AI** | latest | 11235 | 11235 | Headless browser crawling (JS-heavy sites) |

---

## 6. Mappa dipendenze inter-servizio

### Sistema v1 (produzione)

```
document-manager-mf ──→ document-manager-ms ──→ pt-scraper-bfs ──→ tree-service
                              │                       │                   │
                              │                       ├──→ rag-service    ├──→ Crawl4AI
                              │                       │        │          ├──→ Redis
                              │                       │        ├──→ ES    └──→ ES (transparency-nav, transparency-tree)
                              │                       │        ├──→ Ollama (embeddings)
                              │                       │        └──→ Groq API
                              │                       │
                              │                       ├──→ llm-gateway ──→ Ollama / Groq
                              │                       ├──→ ES (transparency-nav, direct)
                              │                       └──→ dati.gov.it CKAN (IPA sync)
                              │
                              └──→ ES (documenti, all indices - direct access)
```

### Sistema v2 (target)

```
                                 ┌──→ ipa-service ──→ Redis, dati.gov.it CKAN
                                 │
                                 ├──→ cdx-service ──→ Wayback Machine CDX API
Browser ──→ API Gateway (nginx) ─┤
          (porta 80)             ├──→ crawl-service ──→ Crawl4AI, Redis
                                 │
                                 ├──→ collection-service ──→ ES, PG, Redis
                                 │       │  (orchestrator)
                                 │       ├──→ cdx-service
                                 │       ├──→ crawl-service
                                 │       ├──→ metadata-service
                                 │       └──→ tree-service (classify)
                                 │
                                 ├──→ metadata-service (stateless)
                                 │
                                 ├──→ tree-service ──→ (admin-service per schema)
                                 │
                                 ├──→ search-service ──→ ES (read-only)
                                 │
                                 ├──→ admin-service ──→ ES (admin-config), PG (audit_log)
                                 │
                                 ├──→ analysis-service ──→ collection-service, llm-gateway
                                 │
                                 ├──→ rag-service ──→ ES (url-entries), llm-gateway
                                 │
                                 └──→ llm-gateway ──→ Ollama / Groq
```

---

## 7. Data Store — Indici e Schemi

### Elasticsearch Indices

| Indice | Sistema | Creato da | Letto da | Scopo |
|--------|---------|-----------|----------|-------|
| `transparency-nav` | v1 | tree-service (crawl) | pt-scraper-bfs, tree-service, document-manager-ms | Documenti navigazione AT (URL, title, metadata, path) |
| `transparency-tree` | v1 | tree-service (crawl) | tree-service | Nodi grezzi del crawl BFS |
| `rag-chunks` | v1 | rag-service (sessioni) | rag-service | Chunk con dense_vector per kNN + BM25 |
| `documenti` | dm | document-manager-ms | document-manager-ms | CRUD documenti interni |
| `url-collections` | v2 | collection-service | collection-service, search-service | Collezioni URL con config e stats |
| `url-entries` | v2 | collection-service | collection-service, search-service, rag-service v2 | URL entries con metadati stratificati (CDX, HTTP, file, structure, user) |
| `admin-config` | v2 | admin-service | admin-service, tree-service v2 | Tabella 1, template metadati, vocabolari |

### PostgreSQL

| Database | Tabella | Sistema | Scopo |
|----------|---------|---------|-------|
| `documentdb` | (JPA entities) | dm | Documenti CRUD |
| `platform` | `audit_log` | v2 | Log operazioni (action, resource, user, timestamp) |
| `platform` | `jobs` | v2 | Job tracking (type, status, progress, log) |

### Redis Keys

| Pattern | Sistema | Scopo | TTL |
|---------|---------|-------|-----|
| `tree:*` | v1 | Cache albero completo | Indefinito |
| `navtree:*` | v1 | Cache albero indexed (tabella1) | Indefinito |
| `nav:last_job:*` | v1 | Ultimo job crawl per URL | Indefinito |
| `filemeta:*` | v1 | Metadata file (HEAD probe) | Indefinito |
| `job:*:nodes` | v1 | Nodi crawl in job | Indefinito |
| DB 1 | v2 | IPA cache | 24h |
| DB 2 | v2 | BFS queue, crawl state | Job lifetime |
| DB 3 | v2 | Collection-service cache | Varies |

---

## 8. Tracciabilità Requisiti Normativi

### d.lgs. 14 marzo 2013, n. 33 — Tracciabilità diretta nel codice

| Articolo | Obbligo | Implementazione nel codice |
|----------|---------|---------------------------|
| **Art. 10** | Programma triennale trasparenza | classifier.py → sezione "Disposizioni generali" |
| **Art. 12** | Atti generali obbligatori | classifier.py → L2 "Atti generali" |
| **Art. 13** | Organi di indirizzo politico | classifier.py → "Organizzazione"; schema ANAC `art13.json` per validazione |
| **Art. 14** | Titolari incarichi politici/dirigenziali | classifier.py → L2 "Titolari di incarichi politici" |
| **Art. 15** | Consulenti e collaboratori | classifier.py → sezione L1 |
| **Art. 16-17** | Dotazione organica, personale | classifier.py → sezione "Personale" (10 L2) |
| **Art. 19** | Bandi di concorso | classifier.py → sezione L1 |
| **Art. 20** | Performance, valutazione, premi | classifier.py → sezione "Performance" (5 L2) |
| **Art. 22** | Enti controllati, società partecipate | classifier.py → sezione L1 |
| **Art. 23** | Provvedimenti | classifier.py → sezione L1 |
| **Art. 24, 35** | Attività e procedimenti | classifier.py → sezione L1 |
| **Art. 26-27** | Sovvenzioni, contributi, sussidi | classifier.py → sezione L1 |
| **Art. 29** | Bilanci preventivo/consuntivo | classifier.py → sezione "Bilanci" (2 L2); pipeline bilancio 3 livelli in api.py |
| **Art. 30** | Beni immobili e gestione patrimonio | classifier.py → sezione L1; schema ANAC `art31.json` |
| **Art. 31** | Controlli e rilievi | classifier.py → sezione L1; schema ANAC `art31.json` |
| **Art. 37** | Bandi di gara e contratti | classifier.py → sezione L1 |
| **Art. 4-bis** | Pagamenti dell'amministrazione | schema ANAC `art4-bis.json` per validazione |
| **Allegato 1 (Tabella 1)** | Struttura 23 sezioni L1 + L2 | classifier.py `TABELLA1` dict; admin-service `_seed_tabella1()` (49 entries); MF components `AT_SECTIONS`/`atSections` arrays |

### Delibere ANAC

| Delibera | Scopo | Implementazione |
|----------|-------|-----------------|
| **Schemi di pubblicazione** | JSON Schema per validazione dati pubblicati | `/publishing-schemas/art13.json`, `art31.json`, `art4-bis.json` — endpoint `/api/publishing/evaluate-batch` e `/api/publishing/extract` |

### Sezioni obbligatorie (19 L1) — Reference

Definite in `analysis-service/src/main.py` (`REQUIRED_SECTIONS`) e in `classifier.py` (`TABELLA1`):

1. Disposizioni generali
2. Organizzazione
3. Consulenti e collaboratori
4. Personale
5. Bandi di concorso
6. Performance
7. Enti controllati
8. Attività e procedimenti
9. Provvedimenti
10. Bandi di gara e contratti
11. Sovvenzioni, contributi, sussidi, vantaggi economici
12. Bilanci
13. Beni immobili e gestione patrimonio
14. Controlli e rilievi sull'amministrazione
15. Servizi erogati
16. Pagamenti dell'amministrazione
17. Opere pubbliche
18. Informazioni ambientali
19. Altri contenuti

---

## 9. Classificazione Requisiti

### A — Requisiti Legali/Normativi (d.lgs. 33/2013)

| ID | Requisito | Servizi coinvolti | Endpoints chiave |
|----|-----------|-------------------|------------------|
| L1 | Classificazione documenti PA in Tabella 1 (23 L1 + L2) | tree-service (v1+v2), classifier.py | `GET /tree/indexed`, `POST /api/tree/classify` |
| L2 | Verifica copertura sezioni obbligatorie | analysis-service, transparency-structure (MF) | `POST /api/analysis/compliance` |
| L3 | Validazione conformità schemi ANAC pubblicazione | pt-scraper-bfs, analysis (MF) | `POST /api/publishing/evaluate-batch`, `POST /api/publishing/extract` |
| L4 | Analisi bilanci (Art. 29) con parsing deterministico | pt-scraper-bfs | `POST /api/bilanci/analysis/dataset` |
| L5 | Gestione schema Tabella 1 (admin editing) | admin-service | `GET/PUT /api/admin/tabella1` |

### B — Requisiti Utente / User Stories

| ID | Requisito | Servizi coinvolti | Endpoints chiave |
|----|-----------|-------------------|------------------|
| U1 | Ricerca PA per nome/codice con auto-complete | ipa-service, pt-scraper-bfs | `GET /administrations?q=` |
| U2 | Discovery automatica URL Amministrazione Trasparente | ipa-service, pt-scraper-bfs | `GET /pa/{code}/transparency-url` |
| U3 | Crawl BFS sito AT e visualizzazione albero | tree-service, crawl-service | `POST /crawl`, `GET /tree/indexed` |
| U4 | Preview documenti da archivio Wayback | document-manager-mf | Component transparency-search |
| U5 | Analisi AI documenti (riassunto, domande) | pt-scraper-bfs, analysis-service | `POST /api/analyze`, `POST /api/analysis/ai-summary` |
| U6 | Chat RAG su documenti selezionati con source validation | rag-service (v1+v2), rag-chat (MF) | `POST /v1/rag/sessions`, `POST /v1/rag/chat/{id}/stream` |
| U7 | Creazione collezioni URL (wizard 4 step) | collection-service, spa-frontend | `POST /api/collections`, `POST /api/collections/{id}/discover` |
| U8 | Enrichment metadati (HTTP HEAD + file internal) | metadata-service | `POST /api/enrich/http`, `POST /api/enrich/file` |
| U9 | Tagging e annotazione documenti | collection-service | `POST /api/collections/{id}/entries/bulk-tag` |
| U10 | Export collezione (JSON/CSV) | collection-service | `GET /api/collections/{id}/export` |
| U11 | Merge collezioni CDX + Live | collection-service | `POST /api/collections/{id}/merge` |
| U12 | Mappa geografica PA (Leaflet) | document-manager-mf | Component transparency-search |

### C — Requisiti Tecnici / Infrastruttura

| ID | Requisito | Servizi coinvolti | Meccanismo |
|----|-----------|-------------------|------------|
| T1 | Smart routing LLM (locale vs cloud) | llm-gateway (v1+v2) | Circuit breaker, sensitive content detection, prefer_groq mode |
| T2 | Rate limiting API esterne | cdx-service, metadata-service, pt-scraper-bfs | Thread-safe rate limiter (12 req/min, 5s delay) |
| T3 | Health check aggregato | admin-service | `GET /api/admin/health/services` (timing, status per servizio) |
| T4 | Audit logging | admin-service | PostgreSQL `audit_log`, `POST /api/admin/audit` |
| T5 | API Gateway centralizzato | api-gateway (nginx) | Reverse proxy, SSE support, `client_max_body_size 50M` |
| T6 | Job tracking asincrono | collection-service | Saga pattern, PostgreSQL `jobs`, BackgroundTasks |
| T7 | Caching multi-livello | Redis (tree, IPA, file meta), disk (/tmp/doc_text_cache), ES | TTL-based, in-memory |
| T8 | Hybrid search (kNN + BM25 + RRF) | rag-service v1 | dense_vector cosine + text + reciprocal rank fusion |
| T9 | Sincronizzazione IPA da dati.gov.it | ipa-service, pt-scraper-bfs | CKAN API, ~22K PA, on-start optional |
| T10 | Proxy documenti cross-origin | pt-scraper-bfs | `GET /api/download?url=` |

---

## Riepilogo quantitativo

| Metrica | v1 | document-manager | v2 | Totale |
|---------|:---:|:----------------:|:---:|:------:|
| Servizi applicativi | 4 | 2 | 13 | **19** |
| API endpoints (unici) | ~24 | ~45 | ~55 | **~124** |
| Righe di codice lette | ~5750 | ~2500 (controllori) + ~3400 (MF) | ~2100 | **~13750** |
| Indici ES | 3 | 1 | 3 | **7** |
| Tabelle PostgreSQL | 0 | JPA entities | 2 | **2+** |
| Schemi JSON ANAC | 3 | — | — | **3** |
| Sezioni d.lgs. 33/2013 tracciate | 23 L1 + L2 | 14 (MF) | 19 obbligatorie | **23 L1** |
