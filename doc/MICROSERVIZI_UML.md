# Documentazione Tecnica dei Microservizi — Base-ANAC

> Versione 1.0 — Generato il 2025-07-11  
> Architettura a microservizi per il monitoraggio della trasparenza delle Pubbliche Amministrazioni ai sensi del d.lgs. 33/2013

---

## Sommario

1. [Panoramica Architetturale](#1-panoramica-architetturale)
2. [Diagramma dei Componenti (Component Diagram)](#2-diagramma-dei-componenti)
3. [Diagramma di Deployment](#3-diagramma-di-deployment)
4. [Schede Tecniche dei Microservizi](#4-schede-tecniche-dei-microservizi)
   - 4.1 [v1 — pt-transparency-app (produzione)](#41-v1--pt-transparency-app-produzione)
   - 4.2 [Document Manager (produzione)](#42-document-manager-produzione)
   - 4.3 [Platform v2 (sviluppo)](#43-platform-v2-sviluppo)
5. [Diagrammi di Sequenza](#5-diagrammi-di-sequenza)
6. [Matrice di Tracciabilità Requisiti ↔ Microservizi](#6-matrice-di-tracciabilità)
7. [Schemi di Pubblicazione ANAC](#7-schemi-di-pubblicazione-anac)

---

## 1. Panoramica Architetturale

Il sistema Base-ANAC è composto da **tre sotto-sistemi** interconnessi attraverso reti Docker e proxy HTTP:

| Sotto-sistema | Stato | Servizi | Stack tecnologico |
|---|---|---|---|
| **pt-transparency-app** (v1) | ✅ Produzione | 8 container | Python 3.11 (FastAPI), Elasticsearch 8.17, Redis 7, Ollama |
| **Document Manager** | ✅ Produzione | 4 container | Java 17 (Spring Boot 3), Angular 12, PostgreSQL 15, ES 8.17 |
| **Platform v2** | 🚧 Sviluppo | 13+ container | Python 3.11 (FastAPI), Java 17 (Spring Boot), Angular 17, nginx, PostgreSQL 15, ES 8.17 |

### Origine normativa

L'intero sistema nasce dall'esigenza di **verificare e monitorare la conformità** dei siti istituzionali delle Pubbliche Amministrazioni italiane rispetto a:

- **d.lgs. 14 marzo 2013, n. 33** — Riordino della disciplina riguardante il diritto di accesso civico e gli obblighi di pubblicità, trasparenza e diffusione di informazioni da parte delle pubbliche amministrazioni
- **Allegato 1, Tabella 1** del d.lgs. 33/2013 — Struttura obbligatoria della sezione "Amministrazione Trasparente" (23 macro-sezioni L1, ~80 sotto-sezioni L2)
- **Delibere ANAC** — Schemi di pubblicazione JSON per la validazione strutturata dei dati (art. 13, art. 4-bis, art. 31)
- **Indice delle Pubbliche Amministrazioni (IPA)** — Registro ufficiale `indicepa.gov.it` per l'anagrafica e i dati di contatto delle PA

---

## 2. Diagramma dei Componenti

```mermaid
graph TB
    subgraph "Browser Utente"
        UI_MF["document-manager-mf<br/>(Angular 12 — :4216)"]
        UI_WEB["pt-scraper-bfs/web<br/>(HTML/JS statico — :18081)"]
    end

    subgraph "Document Manager"
        DM_MS["document-manager-ms<br/>(Spring Boot — :8081)"]
        DM_PG[("PostgreSQL 15<br/>(:5433)")]
        DM_ES[("Elasticsearch<br/>(:29200)")]
    end

    subgraph "pt-transparency-app (v1)"
        PT_API["pt-scraper-bfs<br/>(FastAPI — :18081)"]
        PT_TREE["tree-service<br/>(FastAPI — :8002)"]
        PT_RAG["rag-service<br/>(FastAPI — :18090)"]
        PT_LLM["llm-gateway<br/>(FastAPI — :8088)"]
        PT_ES[("Elasticsearch<br/>(:9200)")]
        PT_REDIS[("Redis 7")]
        PT_OLLAMA["Ollama LLM"]
        PT_C4AI["Crawl4AI<br/>(:11235)"]
    end

    subgraph "Platform v2 (in sviluppo)"
        direction TB
        GW["API Gateway<br/>(nginx — :80)"]
        SPA["spa-frontend<br/>(Angular 17)"]
        V2_IPA["ipa-service<br/>(:8001)"]
        V2_CRAWL["crawl-service<br/>(:8002)"]
        V2_CDX["cdx-service<br/>(:8003)"]
        V2_META["metadata-service<br/>(:8004)"]
        V2_COLL["collection-service<br/>(:8005)"]
        V2_ADMIN["admin-service<br/>(:8006)"]
        V2_RAG["rag-service<br/>(:8007)"]
        V2_LLM["llm-gateway<br/>(:8008)"]
        V2_TREE["tree-service<br/>(:8009)"]
        V2_SEARCH["search-service<br/>(:8010)"]
        V2_ANALYSIS["analysis-service<br/>(:8011)"]
        V2_ES[("Elasticsearch")]
        V2_PG[("PostgreSQL")]
        V2_REDIS[("Redis")]
    end

    UI_MF --> DM_MS
    UI_WEB --> PT_API
    DM_MS --> DM_PG
    DM_MS --> DM_ES
    DM_MS -->|"proxy /api/v1/transparency"| PT_API
    DM_MS -->|"cross-stack ES"| PT_ES
    PT_API --> PT_TREE
    PT_API --> PT_RAG
    PT_API --> PT_LLM
    PT_TREE --> PT_ES
    PT_TREE --> PT_C4AI
    PT_TREE --> PT_REDIS
    PT_RAG --> PT_ES
    PT_RAG --> PT_LLM
    PT_LLM --> PT_OLLAMA
    GW --> SPA
    GW --> V2_IPA
    GW --> V2_CRAWL
    GW --> V2_CDX
    GW --> V2_META
    GW --> V2_COLL
    GW --> V2_ADMIN
    GW --> V2_RAG
    GW --> V2_LLM
    GW --> V2_TREE
    GW --> V2_SEARCH
    GW --> V2_ANALYSIS
    V2_COLL --> V2_ES
    V2_COLL --> V2_PG
    V2_COLL --> V2_CDX
    V2_COLL --> V2_CRAWL
    V2_COLL --> V2_META
    V2_COLL --> V2_TREE
    V2_ADMIN --> V2_ES
    V2_ADMIN --> V2_PG
    V2_SEARCH --> V2_ES
    V2_RAG --> V2_ES
    V2_RAG --> V2_LLM
    V2_ANALYSIS --> V2_LLM
```

---

## 3. Diagramma di Deployment

```mermaid
graph TB
    subgraph "Host Docker"
        subgraph "docker network: pt-transparency_backend"
            C1["pt-scraper-bfs"]
            C2["tree-service"]
            C3["rag-service"]
            C4["llm-gateway"]
            C5["elasticsearch :9200"]
            C6["redis"]
            C7["ollama"]
            C8["crawl4ai"]
        end

        subgraph "docker network: document-manager_default"
            C9["document-manager-ms"]
            C10["document-manager-mf"]
            C11["postgres :5433"]
            C12["elasticsearch :29200"]
        end

        subgraph "docker network: platform"
            C13["api-gateway :80"]
            C14["spa-frontend"]
            C15["ipa-service"]
            C16["crawl-service"]
            C17["cdx-service"]
            C18["metadata-service"]
            C19["collection-service"]
            C20["admin-service"]
            C21["search-service"]
            C22["tree-service v2"]
            C23["rag-service v2"]
            C24["llm-gateway v2"]
            C25["analysis-service"]
            C26["elasticsearch v2"]
            C27["postgres v2"]
            C28["redis v2"]
        end

        C9 -.->|"external_link"| C5
        C9 -.->|"proxy HTTP"| C1
    end
```

---

## 4. Schede Tecniche dei Microservizi

### 4.1 v1 — pt-transparency-app (produzione)

---

#### 4.1.1 pt-scraper-bfs

| Proprietà | Valore |
|---|---|
| **Ruolo** | Backend principale, API gateway e orchestratore di tutti i servizi v1 |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 18081 |
| **Sorgente** | `pt-transparency-app/pt-scraper-bfs/api.py` (~3100 righe) |
| **Frontend integrato** | `pt-scraper-bfs/web/` (HTML/JS statico servito via `/trasparenza`) |

**Origine normativa:** Questo servizio implementa direttamente i requisiti del d.lgs. 33/2013:
- **Art. 9** (Accesso alle informazioni) — fornisce un'interfaccia per consultare la sezione AT delle PA
- **Art. 43** (Responsabile per la trasparenza) — fornisce strumenti di audit e verifica della conformità
- **Allegato 1** — orchestra la riorganizzazione dei contenuti secondo la Tabella 1
- **Art. 13, 4-bis, 31** — validazione degli schemi di pubblicazione ANAC

##### Catalogo API (25 endpoint)

| Metodo | Path | Descrizione | Requisito |
|---|---|---|---|
| GET | `/trasparenza` | Serve la SPA frontend statica | — |
| GET | `/api/features` | Feature flags attive | — |
| GET | `/api/download` | Download file da URL esterna | Art. 9 (accesso documenti) |
| GET | `/api/administrations` | Lista PA da IPA | Art. 1 c. 2 d.lgs. 165/2001 |
| GET | `/api/pas` | Lista PA (alias) | Art. 1 c. 2 d.lgs. 165/2001 |
| GET | `/api/administrations/{code}` | Dettaglio singola PA | IPA |
| GET | `/api/pa/{code}/transparency-url` | URL sezione AT della PA | Art. 9 c. 1 |
| POST | `/api/pa/{pa_id}/crawl` | Avvia crawl BFS della sezione AT | Requisito funzionale: crawling |
| GET | `/api/pa/{pa_id}/structure` | Albero AT riorganizzato (schema=tabella1 o raw) | **All. 1 Tab. 1** |
| GET | `/api/pa/{pa_id}/files` | Lista file/documenti trovati | Art. 9 |
| GET | `/api/pa/{pa_id}/analysis/strategic` | Analisi strategica di conformità | Art. 43 (monitoraggio) |
| GET | `/api/pa/{pa_id}/audit/bilanci` | Audit sezione Bilanci | Art. 29 (Bilanci) |
| POST | `/api/pipeline/rag/pdf` | Pipeline RAG: ingest PDF → ES → sessione chat | Requisito funzionale: analisi documenti |
| POST | `/api/rag/validate-documents` | Validazione documenti per sessione RAG | — |
| POST | `/api/rag/sessions` | Crea sessione RAG | — |
| GET | `/api/rag/sessions/{id}/sources` | Fonti della sessione RAG | — |
| POST | `/api/rag/chat/{id}/stream` | Chat RAG in streaming (SSE) | — |
| POST | `/api/sync` | Sincronizzazione anagrafica IPA | IPA |
| GET | `/api/sync/status` | Stato sincronizzazione IPA | IPA |
| POST | `/api/analyze` | Analisi conformità con LLM | Art. 43 |
| POST | `/api/bilanci/analysis/dataset` | Estrazione dataset bilancio (pipeline 3 livelli) | **Art. 29** |
| GET | `/api/publishing/schemas` | Lista schemi ANAC disponibili | Del. ANAC |
| POST | `/api/publishing/evaluate-batch` | Valutazione batch conformità schema ANAC | **Art. 13, 4-bis, 31** |
| POST | `/api/publishing/extract` | Estrazione dati conformi a schema ANAC via LLM | **Art. 13, 4-bis, 31** |
| POST | `/api/publishing/upload` | Upload schema di pubblicazione ANAC | Del. ANAC |

##### Pipeline Bilancio (3 livelli) — Art. 29

```mermaid
flowchart TD
    A["POST /api/bilanci/analysis/dataset"] --> B{"Livello 1:<br/>Regex deterministico"}
    B -->|"trovati totali"| C["Risposta con flag<br/>'estrazione deterministica<br/>dai dati del documento'"]
    B -->|"non trovati"| D{"Livello 2:<br/>RAG + LLM"}
    D -->|"risposta valida"| E["Risposta con fonti RAG"]
    D -->|"fallimento"| F{"Livello 3:<br/>LLM diretto"}
    F --> G["Risposta LLM puro"]
```

---

#### 4.1.2 tree-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Crawling BFS e classificazione dei contenuti AT secondo Allegato 1 |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8002 |
| **Sorgente** | `pt-transparency-app/tree-service/src/api.py`, `crawler.py`, `classifier.py` |
| **Dipendenze** | Elasticsearch, Redis, Crawl4AI |

**Origine normativa:** Questo servizio è l'implementazione diretta dell'**Allegato 1, Tabella 1** del d.lgs. 33/2013.

- `_tabella1_spec()` definisce le **23 macro-sezioni L1** e le rispettive sotto-sezioni L2, rispecchiando fedelmente la struttura imposta dal decreto
- `_match_tabella1()` classifica ogni documento crawlato nella sezione AT corretta (path-first matching + keyword fallback)
- `classifier.py` contiene il classificatore NLP che mappa testi alle sezioni L1/L2

##### Catalogo API (9 endpoint)

| Metodo | Path | Descrizione | Requisito |
|---|---|---|---|
| GET | `/health` | Health check | — |
| POST | `/auth/login` | Autenticazione (JWT) | — |
| POST | `/crawl` | Avvia crawl BFS di un URL AT | Req. funzionale: crawling |
| GET | `/tree` | Albero raw (dalla memoria) | — |
| GET | `/tree/indexed` | **Albero riorganizzato per schema** (tabella1/raw) | **All. 1 Tab. 1** |
| GET | `/tree/indexed/diagnostics` | Diagnostica classificazione | Art. 43 |
| GET | `/nav/search` | Ricerca nei nav docs | Art. 9 |
| GET | `/files` | Lista file trovati dal crawl | Art. 9 |
| POST | `/report` | Genera report di conformità | Art. 43 |
| GET | `/files/status` | Stato elaborazione file | — |

##### Le 23 macro-sezioni L1 (Allegato 1 d.lgs. 33/2013)

```
 1. Disposizioni generali          13. Sovvenzioni, contributi, sussidi
 2. Organizzazione                 14. Bilanci
 3. Consulenti e collaboratori     15. Beni immobili e gestione patrimonio
 4. Personale                      16. Controlli e rilievi sull'amministrazione
 5. Bandi di concorso              17. Servizi erogati
 6. Performance                    18. Pagamenti dell'amministrazione
 7. Enti controllati               19. Opere pubbliche
 8. Attività e procedimenti        20. Pianificazione e governo del territorio
 9. Provvedimenti                  21. Informazioni ambientali
10. Controlli sulle imprese        22. Strutture sanitarie private accreditate
11. Bandi di gara e contratti      23. Interventi straordinari e di emergenza
12. Criteri e modalità             --- Altri contenuti
```

---

#### 4.1.3 rag-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Retrieval-Augmented Generation per analisi documentale |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 18090 |
| **Sorgente** | `pt-transparency-app/rag-service/server.py` (~1200 righe) |
| **Dipendenze** | Elasticsearch (indice RAG), llm-gateway |

**Origine normativa:** Supporta l'**Art. 43** (monitoraggio della trasparenza) fornendo strumenti di analisi intelligente dei documenti pubblicati dalle PA. Non è direttamente imposto dal decreto, ma è un **requisito funzionale** per rendere efficace la verifica di conformità.

##### Catalogo API (6 endpoint)

| Metodo | Path | Descrizione | Requisito |
|---|---|---|---|
| GET | `/health` | Health check | — |
| POST | `/v1/rag/validate-documents` | Validazione documenti prima di indicizzazione | Req. funzionale |
| POST | `/v1/rag/sessions` | Crea sessione di chat con documenti selezionati | Req. funzionale |
| GET | `/v1/rag/sessions/{id}/sources` | Fonti utilizzate nella sessione | Req. funzionale |
| POST | `/v1/rag/sessions/{id}/retrieve` | Retrieval ibrido (kNN + BM25) | Req. funzionale |
| POST | `/v1/rag/chat/{id}/stream` | Chat streaming con citazioni verificate (SSE) | Req. funzionale |

##### Architettura Retrieval

```mermaid
flowchart LR
    Q["Query utente"] --> TOK["Tokenizzazione<br/>+ espansione sinonimi"]
    TOK --> KNN["kNN vector search<br/>(dense embeddings)"]
    TOK --> BM25["BM25 text search<br/>(sparse)"]
    KNN --> MERGE["Fusione risultati<br/>+ re-ranking lessicale"]
    BM25 --> MERGE
    MERGE --> PROMPT["Costruzione prompt<br/>con citazioni [n]"]
    PROMPT --> LLM["llm-gateway<br/>(Ollama/Groq)"]
    LLM --> VAL["Validazione risposta<br/>vs fonti originali"]
    VAL --> SSE["Streaming SSE<br/>al client"]
```

---

#### 4.1.4 llm-gateway

| Proprietà | Valore |
|---|---|
| **Ruolo** | Router intelligente tra provider LLM (Ollama locale / Groq cloud) |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8088 |
| **Sorgente** | `pt-transparency-app/llm-gateway/server.py` (~400 righe) |
| **Dipendenze** | Ollama (locale), Groq API (cloud) |

**Origine normativa:** Servizio infrastrutturale, nessun requisito normativo diretto. Supporta tutti i servizi che necessitano di capacità LLM.

##### Catalogo API (3 endpoint)

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/health` | Health check con stato provider |
| GET | `/metrics` | Metriche (latenza, contatori, circuit breaker) |
| POST | `/v1/chat/completions` | Completamento chat (OpenAI-compatible) con routing intelligente |

##### Logica di Routing

```mermaid
flowchart TD
    REQ["POST /v1/chat/completions"] --> SENS{"Contenuto<br/>sensibile?"}
    SENS -->|"Sì"| OLLAMA["Ollama (locale)<br/>dati non escono dal server"]
    SENS -->|"No"| PREF{"ROUTER_PREFER_GROQ?"}
    PREF -->|"Sì"| GROQ["Groq Cloud<br/>(bassa latenza)"]
    PREF -->|"No"| OLLAMA
    GROQ -->|"Errore/timeout"| CB{"Circuit breaker<br/>aperto?"}
    CB -->|"No"| OLLAMA
    CB -->|"Sì (>5 fail)"| ERR["503 Service Unavailable"]
```

---

#### 4.1.5 Servizi infrastrutturali v1

| Servizio | Immagine | Porta | Ruolo |
|---|---|---|---|
| **Elasticsearch** | `elasticsearch:8.17.0` | 9200 | Indici `transparency-nav`, `transparency-tree`, RAG embeddings |
| **Redis** | `redis:7-alpine` | — | Cache crawl, code IPA, circuit breaker state |
| **Ollama** | `ollama/ollama:latest` | 11434 | Esecuzione modelli LLM locali (llama3.2) |
| **Crawl4AI** | `unclecode/crawl4ai:latest` | 11235 | Browser headless per rendering JavaScript dei siti PA |

---

### 4.2 Document Manager (produzione)

---

#### 4.2.1 document-manager-ms (Microservizio Java)

| Proprietà | Valore |
|---|---|
| **Ruolo** | Backend Java, gestione documenti interni, proxy verso pt-transparency |
| **Framework** | Java 17 / Spring Boot 3 / Spring Data JPA + ES |
| **Porta** | 8081 |
| **Sorgente** | `document-manager-ms/src/main/java/it/anticorruzione/dev/documentmanager/` |
| **Dipendenze** | PostgreSQL 15, Elasticsearch (locale :29200 + esterno :9200), pt-scraper-bfs |

**Origine normativa:** Implementa la gestione documentale interna per ANAC, fungendo da **gateway unificato** verso il frontend Angular. Attraverso il `TransparencyProxyController` espone al frontend tutte le funzionalità di monitoraggio AT.

##### Controller e API (~45 endpoint)

**1. DocumentoController** — `/api/v1/documenti`

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/` | Lista documenti (paginata) |
| GET | `/{id}` | Dettaglio documento |
| POST | `/` | Crea documento |
| PUT | `/{id}` | Aggiorna documento |
| DELETE | `/{id}` | Elimina documento |
| GET | `/stato/{stato}` | Filtra per stato |
| GET | `/categoria/{categoria}` | Filtra per categoria |
| GET | `/search` | Ricerca testuale |

**2. ElasticsearchController** — `/api/v1/elasticsearch`

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/fulltext` | Ricerca full-text multi-campo |
| GET | `/titolo` | Ricerca per titolo |
| GET | `/descrizione` | Ricerca per descrizione |
| GET | `/autore/{autore}` | Ricerca per autore |
| GET | `/categoria/{cat}` | Ricerca per categoria |
| GET | `/stato/{stato}` | Ricerca per stato |
| GET | `/advanced` | Ricerca avanzata multi-filtro |
| POST | `/reindex` | Re-indicizzazione completa |
| GET | `/indices` | Lista indici ES |
| GET | `/indices/{name}/mapping` | Mapping indice |
| GET | `/indices/{name}/fields` | Campi indice |
| GET | `/indices/{name}/stats` | Statistiche indice |
| GET | `/indices/{name}/metadata` | Metadati indice |
| GET | `/indices/{name}/type` | Tipo indice |

**3. ElasticsearchRepositoryController** — `/api/elasticsearch/repositories`

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/indices` | Lista indici (low-level) |
| GET | `/indices/{name}` | Dettaglio indice |
| GET | `/indices/{name}/mapping` | Mapping |
| GET | `/indices/{name}/settings` | Impostazioni |
| POST | `/search` | Ricerca raw ES |
| GET | `/indices/{name}/documents` | Documenti con paginazione |
| GET | `/indices/{name}/documents/{id}` | Singolo documento |

**4. ExternalDocumentController** — `/api/v1/external-documents`

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/` | Lista documenti esterni |
| GET | `/{id}` | Dettaglio documento esterno |
| GET | `/search` | Ricerca documenti esterni |

**5. TransparencyProxyController** — `/api/v1/transparency`

Proxy completo verso pt-scraper-bfs. Espone al frontend Angular tutti i 20+ endpoint di monitoraggio AT senza che il frontend debba conoscere l'indirizzo del servizio Python.

| Metodo | Path proxy | Servizio target | Requisito |
|---|---|---|---|
| GET | `/administrations` | pt-scraper-bfs `/api/administrations` | IPA |
| GET | `/pas` | pt-scraper-bfs `/api/pas` | IPA |
| GET | `/administrations/{code}` | pt-scraper-bfs `/api/administrations/{code}` | IPA |
| GET | `/pa/{code}/transparency-url` | pt-scraper-bfs `/api/pa/{code}/transparency-url` | Art. 9 |
| POST | `/pa/{paId}/crawl` | pt-scraper-bfs `/api/pa/{paId}/crawl` | Crawling |
| GET | `/pa/{paId}/structure` | pt-scraper-bfs `/api/pa/{paId}/structure` | **All. 1** |
| GET | `/pa/{paId}/files` | pt-scraper-bfs `/api/pa/{paId}/files` | Art. 9 |
| GET | `/pa/{paId}/analysis/strategic` | pt-scraper-bfs `/api/pa/{paId}/analysis/strategic` | Art. 43 |
| GET | `/pa/{paId}/audit/bilanci` | pt-scraper-bfs `/api/pa/{paId}/audit/bilanci` | Art. 29 |
| POST | `/analyze` | pt-scraper-bfs `/api/analyze` | Art. 43 |
| POST | `/pipeline/rag/pdf` | pt-scraper-bfs `/api/pipeline/rag/pdf` | Req. funzionale |
| POST | `/rag/sessions` | pt-scraper-bfs `/api/rag/sessions` | Req. funzionale |
| POST | `/rag/validate-documents` | pt-scraper-bfs `/api/rag/validate-documents` | Req. funzionale |
| GET | `/rag/sessions/{id}/sources` | pt-scraper-bfs `/api/rag/sessions/{id}/sources` | Req. funzionale |
| POST | `/rag/chat/{id}/stream` | pt-scraper-bfs `/api/rag/chat/{id}/stream` | Req. funzionale |
| POST | `/bilanci/analysis/dataset` | pt-scraper-bfs `/api/bilanci/analysis/dataset` | **Art. 29** |
| GET | `/publishing/schemas` | pt-scraper-bfs `/api/publishing/schemas` | Del. ANAC |
| POST | `/publishing/evaluate-batch` | pt-scraper-bfs `/api/publishing/evaluate-batch` | **Art. 13, 4-bis, 31** |
| POST | `/publishing/extract` | pt-scraper-bfs `/api/publishing/extract` | **Art. 13, 4-bis, 31** |
| POST | `/sync` | pt-scraper-bfs `/api/sync` | IPA |
| GET | `/sync/status` | pt-scraper-bfs `/api/sync/status` | IPA |
| GET | `/download` | pt-scraper-bfs `/api/download` | Art. 9 |
| GET | `/pa/{paId}/export` | pt-scraper-bfs | Req. funzionale |
| GET | `/features` | pt-scraper-bfs `/api/features` | — |

---

#### 4.2.2 document-manager-mf (Microfrontend Angular)

| Proprietà | Valore |
|---|---|
| **Ruolo** | Interfaccia utente principale per operatori ANAC |
| **Framework** | Angular 12 / Module Federation |
| **Porta** | 4216 |
| **Sorgente** | `document-manager-mf/src/app/` |
| **Componenti principali** | 12 componenti Angular |

##### Componenti chiave

| Componente | LOC | Funzione | Requisito |
|---|---|---|---|
| `transparency-search` | ~1142 | Ricerca PA, avvio crawl, visualizzazione albero AT | **All. 1**, Art. 9, Art. 43 |
| `rag-chat` | ~859 | Chat RAG con documenti PA | Req. funzionale |
| `document-list` | — | Lista documenti interni ANAC | Gestione interna |
| `document-form` | — | Form CRUD documenti | Gestione interna |
| `elasticsearch-explorer` | — | Esplorazione indici ES | Diagnostica |

---

### 4.3 Platform v2 (sviluppo)

La Platform v2 decompone le funzionalità monolitiche di pt-scraper-bfs in microservizi specializzati, organizzati in **4 domini funzionali** dietro un unico API gateway nginx.

```mermaid
graph TB
    subgraph "API Gateway (nginx :80)"
        GW["Reverse Proxy"]
    end

    subgraph "Dominio PA"
        IPA["ipa-service :8001"]
        CRAWL["crawl-service :8002"]
        TREE["tree-service :8009"]
    end

    subgraph "Dominio CDX / Wayback"
        CDX["cdx-service :8003"]
        META["metadata-service :8004"]
    end

    subgraph "Dominio Docs / Collezioni"
        COLL["collection-service :8005"]
        ADMIN["admin-service :8006"]
        SEARCH["search-service :8010"]
    end

    subgraph "Dominio AI"
        RAG["rag-service :8007"]
        LLM["llm-gateway :8008"]
        ANALYSIS["analysis-service :8011"]
    end

    GW --> IPA & CRAWL & TREE
    GW --> CDX & META
    GW --> COLL & ADMIN & SEARCH
    GW --> RAG & LLM & ANALYSIS

    COLL --> CDX & CRAWL & META & TREE
```

#### Routing nginx

| Prefisso URL | Servizio upstream | Porta |
|---|---|---|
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
| `/` (default) | spa-frontend | 4200 |

---

#### 4.3.1 ipa-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Anagrafica PA — sincronizzazione con Indice PA (indicepa.gov.it) |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8001 |
| **Dipendenze** | Redis (cache) |

**Origine normativa:** **Art. 1 c. 2 d.lgs. 165/2001** e **IPA** — l'elenco delle PA soggette agli obblighi di trasparenza deve corrispondere al registro ufficiale.

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/administrations` | Lista PA (con filtri nome/codice) |
| GET | `/pas` | Lista PA (alias IPA) |
| GET | `/administrations/{code}` | Dettaglio PA |
| GET | `/pa/{code}/transparency-url` | URL sezione AT della PA |
| POST | `/sync` | Aggiorna cache IPA da indicepa.gov.it |
| GET | `/sync/status` | Stato sincronizzazione |

---

#### 4.3.2 crawl-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Orchestrazione crawl dei siti PA tramite Crawl4AI |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8002 |
| **Dipendenze** | Crawl4AI, Redis |
| **Profilo Docker** | `crawl` (opzionale) |

**Origine normativa:** Requisito funzionale derivante dall'Art. 9 (accesso alle informazioni). Il crawling è lo strumento attraverso cui il sistema acquisisce i contenuti pubblicati dalle PA.

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/api/crawl/health` | Health check |
| POST | `/api/crawl` | Avvia crawl BFS di un URL |

---

#### 4.3.3 cdx-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Interrogazione Wayback Machine CDX API per scoperta URL storiche |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8003 |
| **Dipendenze** | Wayback Machine API (esterno) |

**Origine normativa:** Requisito funzionale. Consente di verificare la **storicità** della pubblicazione: se una PA ha pubblicato i dati obbligatori nel tempo, non solo al momento del controllo.

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/discover` | Scoperta URL storiche tramite CDX |
| GET | `/api/availability` | Verifica disponibilità in Wayback Machine |
| GET | `/api/snapshots` | Lista snapshot storici di un URL |

---

#### 4.3.4 metadata-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Estrazione metadati da URL HTTP e file (Content-Type, dimensione, titolo, ecc.) |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8004 |
| **Dipendenze** | — (stateless) |

**Origine normativa:** Requisito funzionale. I metadati estratti (tipo file, dimensione, data modifica) sono necessari per verificare la conformità dei documenti pubblicati.

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/enrich/http` | Estrazione metadati HTTP (HEAD + GET parsing) |
| POST | `/api/enrich/file` | Estrazione metadati da file (PDF, DOCX, ecc.) |
| POST | `/api/extract-single` | Estrazione singola da URL |
| GET | `/api/supported-types` | Tipi file supportati |

---

#### 4.3.5 collection-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | **Orchestratore principale (Saga)** — gestione collezioni di URL, workflow discover→enrich→classify→merge |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8005 |
| **Dipendenze** | Elasticsearch, PostgreSQL, Redis, cdx-service, crawl-service, metadata-service, tree-service |

**Origine normativa:** Implementa il flusso principale di monitoraggio previsto dal d.lgs. 33/2013:
- **Art. 9** — raccolta e organizzazione dei documenti pubblicati
- **All. 1 Tab. 1** — classificazione nella struttura obbligatoria (delegata a tree-service)
- **Art. 43** — strumenti di audit e monitoraggio continuo

##### Modello dati

```
url_collections (PostgreSQL)        url_entries (Elasticsearch)
┌──────────────────────┐            ┌──────────────────────────┐
│ id (UUID)            │            │ entry_id                 │
│ name                 │◄──────────►│ collection_id (FK)       │
│ pa_code              │            │ url                      │
│ root_url             │            │ title                    │
│ status               │            │ content_type             │
│ created_at           │            │ http_status              │
│ updated_at           │            │ file_size                │
└──────────────────────┘            │ at_section_l1            │
                                    │ at_section_l2            │
                                    │ tags[]                   │
                                    │ discovered_at            │
                                    │ enriched_at              │
                                    └──────────────────────────┘
```

| Metodo | Path | Descrizione | Requisito |
|---|---|---|---|
| GET | `/api/collections/health` | Health check | — |
| POST | `/api/collections` | Crea collezione per una PA | Art. 9 |
| GET | `/api/collections` | Lista collezioni (filtri: pa_code, status) | Art. 43 |
| GET | `/api/collections/{id}` | Dettaglio collezione | — |
| PUT | `/api/collections/{id}` | Aggiorna collezione | — |
| DELETE | `/api/collections/{id}` | Elimina collezione | — |
| GET | `/api/collections/{id}/entries` | Lista URL entries | Art. 9 |
| GET | `/api/collections/{id}/entries/{eid}` | Dettaglio entry | — |
| DELETE | `/api/collections/{id}/entries/{eid}` | Elimina entry | — |
| POST | `/api/collections/{id}/entries/bulk-tag` | Tag massivo | — |
| POST | `/api/collections/{id}/entries/bulk-delete` | Eliminazione massiva | — |
| POST | `/api/collections/{id}/discover` | **Saga: scopri URL** (CDX + crawl) | Art. 9 |
| POST | `/api/collections/{id}/enrich` | **Saga: arricchisci metadati** | Req. funzionale |
| POST | `/api/collections/{id}/classify` | **Saga: classifica in AT** | **All. 1 Tab. 1** |
| POST | `/api/collections/{id}/merge` | Merge da altra collezione | — |
| GET | `/api/collections/{id}/tree` | Albero AT della collezione | **All. 1 Tab. 1** |
| GET | `/api/collections/{id}/stats` | Statistiche collezione | Art. 43 |
| GET | `/api/collections/jobs` | Lista job asincroni | — |
| GET | `/api/collections/{id}/jobs` | Job di una collezione | — |
| GET | `/api/collections/jobs/{jid}` | Dettaglio job | — |
| GET | `/api/collections/{id}/export` | Export dati | Req. funzionale |

---

#### 4.3.6 admin-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Gestione configurazione Tabella 1, template, audit log |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8006 |
| **Dipendenze** | Elasticsearch, PostgreSQL, collection-service |

**Origine normativa:** Gestisce la **definizione e manutenzione della Tabella 1** dell'Allegato 1. Il seed iniziale contiene 49 voci (23 L1 + 26 L2) che rispecchiano la struttura imposta dal d.lgs. 33/2013. Fornisce anche audit log per la tracciabilità delle operazioni (Art. 43).

| Metodo | Path | Descrizione | Requisito |
|---|---|---|---|
| GET | `/api/admin/health` | Health check | — |
| GET | `/api/admin/health/services` | Health check di tutti i servizi | — |
| GET | `/api/admin/tabella1` | **Legge la Tabella 1 corrente** | **All. 1 Tab. 1** |
| PUT | `/api/admin/tabella1` | **Aggiorna la Tabella 1** | **All. 1 Tab. 1** |
| GET | `/api/admin/config` | Lista configurazioni | — |
| GET | `/api/admin/config/{key}` | Singola configurazione | — |
| PUT | `/api/admin/config/{key}` | Aggiorna configurazione | — |
| GET | `/api/admin/templates` | Lista template di prompt LLM | — |
| POST | `/api/admin/templates` | Crea template | — |
| DELETE | `/api/admin/templates/{id}` | Elimina template | — |
| GET | `/api/admin/audit` | **Lista audit log** (filtri: action, user, from/to) | **Art. 43** |
| POST | `/api/admin/audit` | Registra evento audit | Art. 43 |

---

#### 4.3.7 tree-service (v2)

| Proprietà | Valore |
|---|---|
| **Ruolo** | Classificazione documenti nelle sezioni AT e costruzione albero |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8009 |
| **Dipendenze** | admin-service (per definizione Tabella 1) |

**Origine normativa:** **Allegato 1 Tabella 1** — implementa la logica di classificazione in versione modulare (riceve la definizione Tabella 1 da admin-service anziché averla hardcoded).

| Metodo | Path | Descrizione | Requisito |
|---|---|---|---|
| GET | `/api/tree/health` | Health check | — |
| POST | `/api/tree/classify` | Classifica lista entry nelle sezioni AT | **All. 1 Tab. 1** |
| POST | `/api/tree/build-tree` | Costruisci albero AT da entries classificate | **All. 1 Tab. 1** |
| GET | `/api/tree/tabella1` | Ritorna definizione Tabella 1 corrente (da admin-service) | **All. 1 Tab. 1** |

---

#### 4.3.8 search-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Ricerca cross-collection su URL entries indicizzate |
| **Framework** | Java 17 / Spring Boot 3 |
| **Porta** | 8010 |
| **Dipendenze** | Elasticsearch |

**Origine normativa:** Requisito funzionale — consente di cercare documenti pubblicati dalle PA anche trasversalmente a più collezioni, facilitando il monitoraggio (Art. 43).

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/entries` | Ricerca URL entries (full-text + filtri) |
| GET | `/entries` | Ricerca semplificata (query params) |
| GET | `/suggest` | Auto-complete |
| GET | `/collections` | Ricerca collezioni |

---

#### 4.3.9 rag-service (v2)

| Proprietà | Valore |
|---|---|
| **Ruolo** | RAG (Retrieval-Augmented Generation) per chat documentale |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8007 |
| **Dipendenze** | Elasticsearch, llm-gateway |
| **Profilo Docker** | `ai` (opzionale) |

**Origine normativa:** Requisito funzionale — strumento di analisi intelligente per Art. 43.

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/api/rag/health` | Health check |
| POST | `/api/rag/chat` | Chat con RAG |
| POST | `/api/rag/retrieve` | Solo retrieval (senza generazione) |

---

#### 4.3.10 llm-gateway (v2)

| Proprietà | Valore |
|---|---|
| **Ruolo** | Gateway unificato per modelli LLM (Ollama/Groq) |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8008 |
| **Dipendenze** | Ollama (opzionale), Groq API (opzionale) |
| **Profilo Docker** | `ai` (opzionale) |

**Origine normativa:** Servizio infrastrutturale, nessun requisito normativo diretto.

| Metodo | Path | Descrizione |
|---|---|---|
| GET | `/api/llm/health` | Health check |
| GET | `/api/llm/models` | Lista modelli disponibili |
| POST | `/api/llm/generate` | Generazione testo |
| POST | `/api/llm/chat` | Chat completion |

---

#### 4.3.11 analysis-service

| Proprietà | Valore |
|---|---|
| **Ruolo** | Analisi di conformità, bilancio, valutazione schemi ANAC |
| **Framework** | Python 3.11 / FastAPI |
| **Porta** | 8011 |
| **Dipendenze** | llm-gateway |
| **Profilo Docker** | `ai` (opzionale) |

**Origine normativa:**
- **Art. 43** — monitoraggio conformità (`/compliance`)
- **Art. 29** — analisi bilancio (`/bilancio`)
- **Art. 13, 4-bis, 31** — valutazione schemi ANAC (`/schema-eval`)

| Metodo | Path | Descrizione | Requisito |
|---|---|---|---|
| GET | `/api/analysis/health` | Health check | — |
| POST | `/api/analysis/compliance` | Analisi conformità AT | **Art. 43** |
| POST | `/api/analysis/bilancio` | Analisi bilancio | **Art. 29** |
| POST | `/api/analysis/schema-eval` | Valutazione conformità schema ANAC | **Art. 13, 4-bis, 31** |
| POST | `/api/analysis/ai-summary` | Riassunto AI da documento | Req. funzionale |

---

#### 4.3.12 api-gateway (nginx)

| Proprietà | Valore |
|---|---|
| **Ruolo** | Reverse proxy + routing + servizio SPA |
| **Tecnologia** | nginx:alpine |
| **Porta** | 80 |

Servizio infrastrutturale. Gestisce il routing URL→microservizio e serve il frontend Angular.

---

## 5. Diagrammi di Sequenza

### 5.1 Flusso Crawl + Classificazione AT (v1)

```mermaid
sequenceDiagram
    actor U as Utente
    participant MF as document-manager-mf
    participant MS as document-manager-ms
    participant API as pt-scraper-bfs
    participant TS as tree-service
    participant C4 as Crawl4AI
    participant ES as Elasticsearch

    U->>MF: Seleziona PA e avvia crawl
    MF->>MS: POST /api/v1/transparency/pa/{id}/crawl
    MS->>API: POST /api/pa/{id}/crawl
    API->>TS: POST /crawl {url, depth}
    TS->>C4: Richiesta pagina HTML
    C4-->>TS: HTML renderizzato
    TS->>TS: BFS: estrai link, classifica nodi
    TS->>ES: Bulk index → transparency-nav
    TS-->>API: {status: ok, nodes: N}
    API-->>MS: 200 OK
    MS-->>MF: 200 OK

    U->>MF: Richiede albero AT
    MF->>MS: GET /api/v1/transparency/pa/{id}/structure?schema=tabella1
    MS->>API: GET /api/pa/{id}/structure?schema=tabella1
    API->>TS: GET /tree/indexed?schema=tabella1
    TS->>ES: Query transparency-nav
    ES-->>TS: Nav docs
    TS->>TS: _match_tabella1() → classifica in L1/L2
    TS->>TS: _build_tree_tabella1_from_nav_docs()
    TS-->>API: Albero conforme All. 1
    API-->>MS: JSON albero
    MS-->>MF: JSON albero
    MF->>U: Visualizza TreeView Tabella 1
```

### 5.2 Flusso Analisi Bilancio con Pipeline 3 Livelli (v1)

```mermaid
sequenceDiagram
    actor U as Utente
    participant MF as document-manager-mf
    participant MS as document-manager-ms
    participant API as pt-scraper-bfs
    participant RAG as rag-service
    participant LLM as llm-gateway

    U->>MF: Richiede analisi bilancio PA
    MF->>MS: POST /api/v1/transparency/bilanci/analysis/dataset
    MS->>API: POST /api/bilanci/analysis/dataset {pa_id, doc}
    
    Note over API: Livello 1: Regex deterministico
    API->>API: _extract_totals(text) — regex su importi
    
    alt Totali trovati
        API-->>MS: {dataset, method: "deterministic"}
    else Nessun totale
        Note over API: Livello 2: RAG + LLM
        API->>RAG: POST /v1/rag/sessions {docs}
        RAG->>RAG: Retrieval ibrido kNN+BM25
        RAG->>LLM: POST /v1/chat/completions {prompt}
        LLM-->>RAG: Risposta strutturata
        RAG-->>API: Dati estratti con fonti
        
        alt Risposta valida
            API-->>MS: {dataset, method: "rag", sources: [...]}
        else Fallimento RAG
            Note over API: Livello 3: LLM diretto
            API->>LLM: POST /v1/chat/completions {full_doc}
            LLM-->>API: Risposta LLM
            API-->>MS: {dataset, method: "llm_direct"}
        end
    end
    
    MS-->>MF: Dataset bilancio
    MF->>U: Visualizza tabella dati bilancio
```

### 5.3 Flusso Valutazione Schemi ANAC (v1)

```mermaid
sequenceDiagram
    actor U as Utente
    participant MF as document-manager-mf
    participant MS as document-manager-ms
    participant API as pt-scraper-bfs
    participant LLM as llm-gateway

    U->>MF: Avvia valutazione schemi ANAC per PA
    MF->>MS: POST /api/v1/transparency/publishing/evaluate-batch
    MS->>API: POST /api/publishing/evaluate-batch {pa_id, schemas}
    
    loop Per ogni schema (art13, art4-bis, art31)
        API->>API: Carica JSON Schema da file
        API->>API: Seleziona documenti AT della sezione pertinente
        API->>LLM: POST /v1/chat/completions<br/>{prompt: "estrai dati conformi allo schema"}
        LLM-->>API: JSON estratto
        API->>API: Valida vs JSON Schema (draft-07)
        
        alt Validazione OK
            API->>API: Registra: schema conforme ✅
        else Errore validazione
            API->>LLM: POST /v1/chat/completions<br/>{prompt: "correggi", errors: [...]}
            LLM-->>API: JSON corretto
            API->>API: Ri-valida (max 3 tentativi)
        end
    end
    
    API-->>MS: {results: [{schema, compliant, data, errors}]}
    MS-->>MF: Risultati valutazione
    MF->>U: Dashboard conformità schemi ANAC
```

### 5.4 Flusso Saga collection-service (v2)

```mermaid
sequenceDiagram
    actor U as Utente
    participant SPA as spa-frontend
    participant GW as API Gateway
    participant COLL as collection-service
    participant CDX as cdx-service
    participant CRAWL as crawl-service
    participant META as metadata-service
    participant TREE as tree-service
    participant ES as Elasticsearch
    participant PG as PostgreSQL

    U->>SPA: Crea collezione per PA
    SPA->>GW: POST /api/collections/ {pa_code, root_url}
    GW->>COLL: POST /api/collections/
    COLL->>PG: INSERT url_collections
    COLL-->>SPA: 201 {collection_id}

    U->>SPA: Avvia discover
    SPA->>GW: POST /api/collections/{id}/discover
    GW->>COLL: POST discover
    
    par Discover parallelo
        COLL->>CDX: POST /api/discover {url}
        CDX-->>COLL: URL da Wayback Machine
    and
        COLL->>CRAWL: POST /api/crawl {url}
        CRAWL-->>COLL: URL da crawl BFS
    end
    
    COLL->>ES: Bulk index url_entries

    U->>SPA: Avvia enrich
    SPA->>GW: POST /api/collections/{id}/enrich
    GW->>COLL: POST enrich
    COLL->>META: POST /api/enrich/http (batch)
    META-->>COLL: Metadati HTTP per ogni URL
    COLL->>ES: Aggiorna url_entries con metadati

    U->>SPA: Avvia classify
    SPA->>GW: POST /api/collections/{id}/classify
    GW->>COLL: POST classify
    COLL->>TREE: POST /api/tree/classify {entries}
    TREE-->>COLL: Sezioni AT (L1/L2) per ogni entry
    COLL->>ES: Aggiorna at_section_l1/l2

    U->>SPA: Visualizza albero AT
    SPA->>GW: GET /api/collections/{id}/tree
    GW->>COLL: GET tree
    COLL->>ES: Query entries classificate
    COLL-->>SPA: Albero conforme All. 1 Tab. 1
```

---

## 6. Matrice di Tracciabilità

### 6.1 Requisiti Normativi ↔ Microservizi

| Riferimento normativo | Descrizione | Microservizi coinvolti | Stato |
|---|---|---|---|
| **d.lgs. 33/2013 Art. 1** | Principio generale di trasparenza | Tutti | ✅ |
| **d.lgs. 33/2013 Art. 9** | Accesso alle informazioni pubblicate | pt-scraper-bfs, tree-service, collection-service | ✅ |
| **d.lgs. 33/2013 Art. 12** | Atti generali | Classificato in Tab. 1 "Disposizioni generali" | ✅ |
| **d.lgs. 33/2013 Art. 13** | Obblighi di pubblicazione: Organizzazione | pt-scraper-bfs (schema-eval), analysis-service | ✅ |
| **d.lgs. 33/2013 Art. 14** | Dirigenti e posizioni organizzative | Classificato in Tab. 1 "Personale" | ✅ |
| **d.lgs. 33/2013 Art. 15** | Consulenti e collaboratori | Classificato in Tab. 1 "Consulenti e collaboratori" | ✅ |
| **d.lgs. 33/2013 Art. 20** | Performance | Classificato in Tab. 1 "Performance" | ✅ |
| **d.lgs. 33/2013 Art. 23** | Contratti pubblici | Classificato in Tab. 1 "Bandi di gara e contratti" | ✅ |
| **d.lgs. 33/2013 Art. 26-27** | Sovvenzioni e contributi | Classificato in Tab. 1 "Sovvenzioni, contributi, sussidi" | ✅ |
| **d.lgs. 33/2013 Art. 29** | Bilanci | pt-scraper-bfs (pipeline bilancio), analysis-service | ✅ |
| **d.lgs. 33/2013 Art. 30** | Beni immobili | Classificato in Tab. 1 "Beni immobili e gestione patrimonio" | ✅ |
| **d.lgs. 33/2013 Art. 31** | Controlli e rilievi | pt-scraper-bfs (schema-eval), analysis-service | ✅ |
| **d.lgs. 33/2013 Art. 4-bis** | Trasparenza nell'utilizzo risorse pubbliche | pt-scraper-bfs (schema-eval), analysis-service | ✅ |
| **d.lgs. 33/2013 Art. 43** | Responsabile della trasparenza — monitoraggio | pt-scraper-bfs (analysis), rag-service, admin-service, analysis-service, search-service | ✅ |
| **All. 1 Tabella 1** | Struttura obbligatoria sezione AT (23 L1 + ~80 L2) | tree-service (v1+v2), admin-service, collection-service | ✅ |
| **Del. ANAC** (art. 13) | Schema JSON pubblicazione: Organizzazione PA | pt-scraper-bfs `/api/publishing/evaluate-batch` | ✅ |
| **Del. ANAC** (art. 4-bis) | Schema JSON pubblicazione: Pagamenti | pt-scraper-bfs `/api/publishing/evaluate-batch` | ✅ |
| **Del. ANAC** (art. 31) | Schema JSON pubblicazione: Controlli e rilievi | pt-scraper-bfs `/api/publishing/evaluate-batch` | ✅ |
| **IPA** (indicepa.gov.it) | Anagrafica ufficiale PA | pt-scraper-bfs `/api/sync`, ipa-service | ✅ |

### 6.2 Requisiti Funzionali ↔ Microservizi

| Requisito funzionale | Descrizione | Microservizi | Stato |
|---|---|---|---|
| **RF-01** Crawling siti PA | Acquisizione contenuti sezione AT tramite BFS | tree-service (v1), crawl-service (v2), Crawl4AI | ✅ Prod |
| **RF-02** Classificazione AT | Riorganizzazione contenuti secondo All. 1 | tree-service (v1+v2), admin-service (v2) | ✅ Prod |
| **RF-03** Analisi documenti RAG | Chat intelligente con documenti PA | rag-service (v1+v2), llm-gateway | ✅ Prod |
| **RF-04** Pipeline bilancio | Estrazione dati bilancio a 3 livelli | pt-scraper-bfs, analysis-service (v2) | ✅ Prod |
| **RF-05** Validazione schemi ANAC | Valutazione conformità JSON Schema | pt-scraper-bfs, analysis-service (v2) | ✅ Prod |
| **RF-06** Sincronizzazione IPA | Aggiornamento anagrafica PA | pt-scraper-bfs, ipa-service (v2) | ✅ Prod |
| **RF-07** Ricerca full-text | Ricerca documenti tramite Elasticsearch | document-manager-ms, search-service (v2) | ✅ Prod |
| **RF-08** Gestione raccolta URL | Collezioni di URL con workflow discover→enrich→classify | collection-service (v2) | 🚧 Dev |
| **RF-09** Discovery storica | Interrogazione Wayback Machine per URL storiche | cdx-service (v2) | 🚧 Dev |
| **RF-10** Estrazione metadati | Arricchimento URL con metadati HTTP/file | metadata-service (v2) | 🚧 Dev |
| **RF-11** Audit trail | Tracciabilità operazioni di monitoraggio | admin-service (v2) | 🚧 Dev |
| **RF-12** Gestione documenti | CRUD documenti interni ANAC | document-manager-ms | ✅ Prod |

---

## 7. Schemi di Pubblicazione ANAC

Il sistema supporta la validazione di **3 schemi JSON** (draft-07) definiti dall'ANAC:

```mermaid
graph LR
    subgraph "Schemi ANAC"
        S1["art13-v2.0.0<br/>Organizzazione PA"]
        S2["art4-bis-v1.0.0<br/>Pagamenti PA"]
        S3["art31-v1.0.0<br/>Controlli e rilievi"]
    end

    subgraph "Sezioni AT coperte"
        AT2["Organizzazione"]
        AT16["Controlli e rilievi"]
        AT18["Pagamenti dell'amm."]
    end

    subgraph "Articoli d.lgs. 33/2013"
        A13["Art. 13"]
        A4B["Art. 4-bis"]
        A31["Art. 31"]
    end

    S1 --> AT2
    S2 --> AT18
    S3 --> AT16
    A13 --> S1
    A4B --> S2
    A31 --> S3
```

| Schema | Articolo | Sezione AT | Varianti (oneOf) | Campi principali |
|---|---|---|---|---|
| **art13-v2.0.0** | Art. 13 | Organizzazione | PA, Ordini professionali, Società/Enti pubblici | Organi di indirizzo, organigramma, contatti, uffici |
| **art4-bis-v1.0.0** | Art. 4-bis | Pagamenti | — (struttura unica) | Ambito temporale, sintesi pagamenti, importo, beneficiario |
| **art31-v1.0.0** | Art. 31 | Controlli e rilievi | Atti OIV, Organismi analoghi, Organi revisione, Corte dei Conti | Data, oggetto, esito, URL atti |

Tutti gli schemi condividono un blocco `intestazione` con: **codiceFiscale** (11 cifre, obbligatorio), **denominazione**, **dataPubblicazione** (GG/MM/AAAA), **dataUltimaModifica**.

**Copertura attuale:** 3 su 13 sezioni L1 hanno uno schema JSON strutturato. Le restanti 10 sezioni sono coperte solo dalla classificazione testuale (tree-service + classifier).

---

## Appendice A — Riepilogo porte e tecnologie

| Servizio | Porta | Linguaggio | Framework | DB/Store |
|---|---|---|---|---|
| pt-scraper-bfs (v1) | 18081 | Python 3.11 | FastAPI | ES 8.17, Redis 7 |
| tree-service (v1) | 8002 | Python 3.11 | FastAPI | ES 8.17, Redis 7 |
| rag-service (v1) | 18090 | Python 3.11 | FastAPI | ES 8.17 |
| llm-gateway (v1) | 8088 | Python 3.11 | FastAPI | — |
| document-manager-ms | 8081 | Java 17 | Spring Boot 3 | PostgreSQL 15, ES 8.17 |
| document-manager-mf | 4216 | TypeScript | Angular 12 | — |
| api-gateway (v2) | 80 | — | nginx | — |
| spa-frontend (v2) | 4200 | TypeScript | Angular 17 | — |
| ipa-service (v2) | 8001 | Python 3.11 | FastAPI | Redis 7 |
| crawl-service (v2) | 8002 | Python 3.11 | FastAPI | Redis 7 |
| cdx-service (v2) | 8003 | Python 3.11 | FastAPI | — |
| metadata-service (v2) | 8004 | Python 3.11 | FastAPI | — |
| collection-service (v2) | 8005 | Python 3.11 | FastAPI | ES 8.17, PG 15, Redis 7 |
| admin-service (v2) | 8006 | Python 3.11 | FastAPI | ES 8.17, PG 15 |
| rag-service (v2) | 8007 | Python 3.11 | FastAPI | ES 8.17 |
| llm-gateway (v2) | 8008 | Python 3.11 | FastAPI | — |
| tree-service (v2) | 8009 | Python 3.11 | FastAPI | — |
| search-service (v2) | 8010 | Java 17 | Spring Boot 3 | ES 8.17 |
| analysis-service (v2) | 8011 | Python 3.11 | FastAPI | — |

---

## Appendice B — Glossario

| Termine | Significato |
|---|---|
| **AT** | Amministrazione Trasparente — sezione obbligatoria dei siti istituzionali delle PA |
| **ANAC** | Autorità Nazionale Anticorruzione |
| **BFS** | Breadth-First Search — algoritmo di crawling |
| **CDX** | Changelist Data indeX — API di Wayback Machine per ricerche storiche |
| **IPA** | Indice delle Pubbliche Amministrazioni (indicepa.gov.it) |
| **L1/L2** | Livello 1 (macro-sezione) / Livello 2 (sotto-sezione) della Tabella 1 |
| **RAG** | Retrieval-Augmented Generation — tecnica AI per risposte basate su fonti |
| **SSE** | Server-Sent Events — protocollo per streaming unidirezionale |
| **Tabella 1** | Struttura obbligatoria della sezione AT definita nell'Allegato 1 del d.lgs. 33/2013 |
