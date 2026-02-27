# Proposta di Integrazione v2 — Piattaforma Trasparenza PA

> **Versione**: 2.0 — 19 febbraio 2026  
> **Ultimo aggiornamento stato**: 26 febbraio 2026  
> **Architettura**: Microservizi puri + Single Page Application unica  
> **Concetto chiave**: File e cartelle come **collezioni di URL** con metadati estraibili  
> **Directory**: `platform/`

---

## Stato di implementazione

| Servizio | Directory | File src | Stato |
|----------|-----------|----------|-------|
| `api-gateway` | `platform/api-gateway/` | nginx.conf | ✅ Configurato |
| `spa-frontend` | `platform/spa-frontend/` | 37 | 🚧 Scaffolding Angular 17 |
| `ipa-service` | `platform/ipa-service/` | 7 | 🚧 Struttura + logica base |
| `tree-service` | `platform/tree-service/` | 5 | 🚧 Struttura + endpoint base |
| `crawl-service` | `platform/crawl-service/` | 4 | 🚧 Struttura base |
| `cdx-service` | `platform/cdx-service/` | 5 | 🚧 Struttura base |
| `metadata-service` | `platform/metadata-service/` | 11 | 🚧 Più avanzato |
| `collection-service` | `platform/collection-service/` | 7 | 🚧 Struttura + logica base |
| `search-service` | `platform/search-service/` | 7 | 🚧 Struttura (Java/Maven) |
| `admin-service` | `platform/admin-service/` | 3 | 📋 Scaffolding minimo |
| `analysis-service` | `platform/analysis-service/` | 3 | 📋 Scaffolding minimo |
| `llm-gateway` | `platform/llm-gateway/` | 2 | 📋 Scaffolding minimo |
| `rag-service` | `platform/rag-service/` | 2 | 📋 Scaffolding minimo |

**Legenda**: ✅ Pronto — 🚧 In sviluppo — 📋 Scaffolding (solo struttura)

> **Nota**: i servizi `ipa-service`, `tree-service`, `rag-service`, `llm-gateway` hanno implementazioni
> funzionanti e in produzione in `pt-transparency-app/`. La directory `platform/` contiene la loro
> futura versione refactored secondo i principi di questa proposta.

---

## Indice

1. [Principi architetturali](#1-principi-architetturali)
2. [Concetto: URL Collection](#2-concetto-url-collection)
3. [Mappa dei microservizi](#3-mappa-dei-microservizi)
4. [API Gateway e contratti](#4-api-gateway-e-contratti)
5. [Single Page Application](#5-single-page-application)
6. [Pagina di amministrazione](#6-pagina-di-amministrazione)
7. [Modello dati — URL Collection](#7-modello-dati--url-collection)
8. [Flusso utente integrato](#8-flusso-utente-integrato)
9. [Dettaglio microservizi](#9-dettaglio-microservizi)
10. [Infrastruttura Docker](#10-infrastruttura-docker)
11. [Piano di implementazione](#11-piano-di-implementazione)
12. [Rischi e mitigazioni](#12-rischi-e-mitigazioni)

---

## 1. Principi architetturali

### 1.1 Microservizi puri

Ogni servizio ha **una sola responsabilità**, un proprio container Docker, API REST indipendente, e comunica con gli altri esclusivamente via HTTP/eventi. Nessun servizio contiene logica mista (es. crawl + analisi + UI).

| Principio | Applicazione |
|-----------|-------------|
| **Single Responsibility** | Ogni servizio fa una cosa sola: IPA, crawl, CDX, metadata, tree, RAG, etc. |
| **Indipendenza di deploy** | Ciascun container è rebuildabile/aggiornabile senza toccare gli altri |
| **Database per servizio** | Ogni servizio ha il proprio indice ES o schema DB; nessun accesso diretto al DB di un altro servizio |
| **Comunicazione via API** | Solo HTTP REST sincrono + Redis pub/sub per eventi asincroni |
| **Nessun frontend nei servizi** | Tutti i servizi sono API-only; l'unica UI è la SPA Angular |
| **API Gateway** | Un reverse proxy (Nginx/Traefik) espone un unico punto di ingresso |

### 1.2 Single Page Application

**Una sola applicazione frontend** (Angular) serve tutte le funzionalità: selezione PA, navigazione AT, archivi CDX, gestione documenti, analisi AI, RAG, **e amministrazione**. Nessun frontend separato per pt-scraper-bfs o wayback.

### 1.3 File come collezioni di URL

Il concetto centrale della piattaforma è che **un file non esiste come entità a sé stante**, ma come **URL** con metadati associati estratti a diversi livelli:

```
URL = identità primaria del file
  ├── Metadati CDX       → timestamp, digest, mimetype, statuscode (da Wayback Machine)
  ├── Metadati HTTP      → content-type, content-length, last-modified, server (da HEAD request)
  ├── Metadati File      → titolo, autore, pagine, paragrafi, fogli (da parsing del contenuto)
  ├── Metadati Struttura → sezione AT L1/L2 di appartenenza (da classificazione d.lgs. 33)
  └── Metadati Utente    → tag, note, validazione, stato review (da admin panel)
```

Una **"cartella"** è semplicemente un URL-prefisso che raggruppa URL figli per path. Non esiste il concetto di filesystem: solo **collezioni di URL organizzate per prefisso e per classificazione normativa**.

---

## 2. Concetto: URL Collection

### 2.1 Definizione

Una **URL Collection** è un insieme di URL che condividono un contesto comune:

```typescript
interface UrlCollection {
  id: string;                    // UUID
  pa_id: string;                 // codice IPA della PA
  name: string;                  // es. "Comune di Roma — AT 2024"
  root_url: string;              // es. "https://www.comune.roma.it/amministrazione-trasparente"
  source: 'cdx' | 'live' | 'manual';
  created_at: string;            // ISO 8601
  status: 'discovering' | 'enriching' | 'ready' | 'error';
  stats: {
    total_urls: number;
    by_mimetype: Record<string, number>;
    by_section: Record<string, number>;
    total_size_bytes: number;
  };
}
```

### 2.2 URL Entry

Ogni URL nella collezione è una **URL Entry**:

```typescript
interface UrlEntry {
  id: string;                    // SHA256(collection_id + original_url)
  collection_id: string;
  original_url: string;          // URL originale del file
  archive_url: string | null;    // URL nell'archivio Wayback (se fonte CDX)
  
  // Tipo nodo
  kind: 'file' | 'directory';   // directory = URL-prefisso senza contenuto proprio
  parent_url: string | null;     // URL della directory padre (path-based)
  depth: number;
  
  // Metadati stratificati (ciascuno popolato da un servizio diverso)
  cdx_metadata: CdxMetadata | null;
  http_metadata: HttpMetadata | null;
  file_metadata: FileMetadata | null;
  structure_metadata: StructureMetadata | null;
  user_metadata: UserMetadata | null;
  
  // Stato di enrichment
  enrichment_status: {
    cdx: 'pending' | 'done' | 'error';
    http: 'pending' | 'done' | 'error' | 'skipped';
    file: 'pending' | 'done' | 'error' | 'skipped';
    structure: 'pending' | 'done' | 'error';
  };
}
```

### 2.3 Livelli di metadati

| Livello | Fonte | Servizio responsabile | Costo |
|---------|-------|----------------------|-------|
| **CDX** | Wayback Machine CDX API | `cdx-service` | 0 req extra (nel risultato CDX) |
| **HTTP** | HEAD request all'archive_url | `metadata-service` | 1 req/file, rate limited |
| **File** | Download + parsing del contenuto | `metadata-service` | 1 download + CPU per parsing |
| **Struttura** | Classificazione d.lgs. 33/2013 | `tree-service` | CPU-only, nessuna rete |
| **Utente** | Inserimento manuale da admin panel | `collection-service` | 0 (input utente) |

---

## 3. Mappa dei microservizi

```
┌──────────────────────────────────────────────────────────────────────────────────┐
│                                                                                   │
│   BROWSER ──────────────► SPA Angular (nginx :4200)                              │
│                                     │                                             │
│                                     ▼                                             │
│                            ┌─── API GATEWAY ────┐                                │
│                            │  (nginx :80/443)    │                                │
│                            └────────┬────────────┘                                │
│                                     │                                             │
│                    ┌────────────────┼────────────────────┐                        │
│                    │                │                    │                         │
│         ┌──────────┴──────┐ ┌──────┴────────┐ ┌────────┴────────┐               │
│         │                 │ │               │ │                  │               │
│    DOMINIO PA         DOMINIO CDX      DOMINIO DOCS         DOMINIO AI          │
│                                                                                   │
│  ┌─────────────┐   ┌──────────────┐  ┌──────────────────┐  ┌──────────────┐    │
│  │ ipa-service  │   │ cdx-service  │  │collection-service│  │ rag-service  │    │
│  │  :8001       │   │  :8003       │  │  :8005           │  │  :8007       │    │
│  └─────────────┘   └──────────────┘  └──────────────────┘  └──────────────┘    │
│                                                                                   │
│  ┌─────────────┐   ┌──────────────┐  ┌──────────────────┐  ┌──────────────┐    │
│  │ crawl-service│   │metadata-svc  │  │  admin-service   │  │ llm-gateway  │    │
│  │  :8002       │   │  :8004       │  │  :8006           │  │  :8008       │    │
│  └─────────────┘   └──────────────┘  └──────────────────┘  └──────────────┘    │
│                                                                                   │
│  ┌─────────────┐   ┌──────────────┐  ┌──────────────────┐  ┌──────────────┐    │
│  │ tree-service │   │              │  │  search-service  │  │ analysis-svc │    │
│  │  :8009       │   │              │  │  :8010           │  │  :8011       │    │
│  └─────────────┘   │              │  └──────────────────┘  └──────────────┘    │
│                     │              │                                              │
│                     │              │                                              │
│  ══════════════════════════════════════════════════════════════════════════       │
│  DATA LAYER                                                                      │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │Elasticsearch │  │    Redis     │  │  PostgreSQL  │  │   Ollama     │         │
│  │    :9200     │  │    :6379     │  │    :5432     │  │   :11434     │         │
│  └─────────────┘  └──────────────┘  └──────────────┘  └──────────────┘         │
│                                                                                   │
│  ┌─────────────┐                                                                 │
│  │  crawl4ai   │                                                                 │
│  │   :11235    │                                                                 │
│  └─────────────┘                                                                 │
└──────────────────────────────────────────────────────────────────────────────────┘
```

### Inventario servizi

| # | Servizio | Porta | Responsabilità unica | Stack | Origine |
|---|----------|-------|---------------------|-------|---------|
| 1 | **ipa-service** | 8001 | Ricerca e risoluzione PA da IPA, discovery URL trasparenza | Python/FastAPI | Estratto da pt-scraper-bfs (`ipa.py`) |
| 2 | **crawl-service** | 8002 | BFS crawl live dei siti PA via crawl4ai, produzione URL grezzi | Python/FastAPI | Estratto da tree-service (`crawler.py`) |
| 3 | **cdx-service** | 8003 | Query Wayback Machine CDX API, discovery URL archiviati, rate limiting | Python/FastAPI | Estratto da wayback_fullstack (`api_handler.py`) |
| 4 | **metadata-service** | 8004 | Estrazione metadati HTTP + file-internal (multi-formato), enrichment URL entries | Python/FastAPI | Nuovo, basato su FILE_EXTRACTOR_SPEC.md |
| 5 | **collection-service** | 8005 | CRUD URL Collections + URL Entries, persistenza ES, gestione stati, metadati utente | Python/FastAPI | Nuovo (orchestratore centrale) |
| 6 | **admin-service** | 8006 | Gestione configurazioni, regole di classificazione, template metadati, audit log | Python/FastAPI | Nuovo |
| 7 | **rag-service** | 8007 | RAG multi-documento, embeddings, chat con streaming SSE | Python/FastAPI | Esistente (rag-service) |
| 8 | **llm-gateway** | 8008 | Router Groq/Ollama, caching risposte LLM | Python/FastAPI | Esistente (llm-gateway) |
| 9 | **tree-service** | 8009 | Classificazione d.lgs. 33/2013 (tabella1), costruzione albero AT da URL entries | Python/FastAPI | Evoluto da tree-service (solo logica albero, no crawl) |
| 10 | **search-service** | 8010 | Ricerca full-text cross-collection, aggregazioni, filtri avanzati | Java/Spring Boot | Evoluto da document-manager-ms |
| 11 | **analysis-service** | 8011 | Analisi AI documenti, parser bilanci, valutazione schema ANAC | Python/FastAPI | Estratto da pt-scraper-bfs (endpoint `/api/analyze`, bilanci) |
| 12 | **api-gateway** | 80 | Reverse proxy, routing, CORS, rate limiting globale | Nginx | Nuovo |
| 13 | **spa-frontend** | 4200 | Unica SPA Angular — tutte le viste utente + admin | Angular 17 | Evoluto da document-manager-mf |

---

## 4. API Gateway e contratti

### 4.1 Routing

L'API Gateway (Nginx) espone un unico dominio e smista le richieste per prefisso:

```nginx
# api-gateway.conf

upstream ipa_service       { server ipa-service:8001; }
upstream crawl_service     { server crawl-service:8002; }
upstream cdx_service       { server cdx-service:8003; }
upstream metadata_service  { server metadata-service:8004; }
upstream collection_service { server collection-service:8005; }
upstream admin_service     { server admin-service:8006; }
upstream rag_service       { server rag-service:8007; }
upstream llm_gateway       { server llm-gateway:8008; }
upstream tree_service      { server tree-service:8009; }
upstream search_service    { server search-service:8010; }
upstream analysis_service  { server analysis-service:8011; }

server {
    listen 80;

    # SPA Angular — fallback per tutte le route non-API
    location / {
        proxy_pass http://spa-frontend:4200;
    }

    # === DOMINIO PA ===
    location /api/ipa/          { proxy_pass http://ipa_service/api/; }
    location /api/crawl/        { proxy_pass http://crawl_service/api/; }
    location /api/tree/         { proxy_pass http://tree_service/api/; }

    # === DOMINIO CDX ===
    location /api/cdx/          { proxy_pass http://cdx_service/api/; }
    location /api/metadata/     { proxy_pass http://metadata_service/api/; }

    # === DOMINIO DOCS ===
    location /api/collections/  { proxy_pass http://collection_service/api/; }
    location /api/admin/        { proxy_pass http://admin_service/api/; }
    location /api/search/       { proxy_pass http://search_service/api/; }

    # === DOMINIO AI ===
    location /api/rag/          { proxy_pass http://rag_service/api/; }
    location /api/analysis/     { proxy_pass http://analysis_service/api/; }
    location /api/llm/          { proxy_pass http://llm_gateway/api/; }
}
```

### 4.2 Contratti API per servizio

#### ipa-service (:8001)

```
GET  /api/search?q={query}&limit={n}          → Lista PA matching
GET  /api/{pa_id}                              → Dettaglio PA (codice, nome, sito, CF, regione)
GET  /api/{pa_id}/transparency-url             → URL Amministrazione Trasparente
POST /api/sync                                 → Sincronizza cache IPA da CKAN
```

#### cdx-service (:8003)

```
POST /api/discover                             → Scopri URL archiviati per un dominio/path
  body: { url, file_types[], scan_mode, limit, start_date, end_date }
  return: { urls: UrlEntry[], stats: {...} }

GET  /api/availability?url={url}               → Verifica disponibilità su Wayback
POST /api/save                                 → Salva URL su Wayback Machine
GET  /api/snapshots?url={url}&limit={n}        → Lista snapshot temporali per un URL
GET  /api/health                               → Health check + rate limiter status
```

#### metadata-service (:8004)

```
POST /api/enrich/http                          → Arricchisci URL entries con metadati HTTP
  body: { entries: [{url, archive_url}] }      (batch, rate-limited)
  return: { results: [{url, http_metadata}] }

POST /api/enrich/file                          → Arricchisci con metadati file-internal
  body: { entries: [{url, archive_url, mimetype}] }
  return: { results: [{url, file_metadata}] }

POST /api/extract-single                       → Estrai metadati completi per un singolo URL
  body: { url, archive_url, mimetype }
  return: { cdx_metadata, http_metadata, file_metadata }

GET  /api/supported-types                      → Lista MIME types supportati per estrazione
```

#### collection-service (:8005) — orchestratore

```
# Collections CRUD
GET    /api/collections                        → Lista collezioni (filtrabili per pa_id, source, status)
POST   /api/collections                        → Crea nuova collezione
GET    /api/collections/{id}                   → Dettaglio collezione
PUT    /api/collections/{id}                   → Aggiorna collezione
DELETE /api/collections/{id}                   → Elimina collezione e URL entries

# URL Entries dentro una collezione
GET    /api/collections/{id}/urls              → Lista URL entries (paginata, filtrabile)
GET    /api/collections/{id}/urls/{url_id}     → Dettaglio singola URL entry
PUT    /api/collections/{id}/urls/{url_id}     → Aggiorna metadati utente di una URL entry
DELETE /api/collections/{id}/urls/{url_id}     → Rimuovi URL dalla collezione

# Operazioni orchestrate
POST   /api/collections/{id}/discover          → Avvia discovery (chiama cdx-service o crawl-service)
POST   /api/collections/{id}/enrich            → Avvia enrichment metadati (chiama metadata-service)
POST   /api/collections/{id}/classify          → Avvia classificazione AT (chiama tree-service)
GET    /api/collections/{id}/tree              → Albero AT della collezione
GET    /api/collections/{id}/stats             → Statistiche aggregato
POST   /api/collections/{id}/merge/{other_id}  → Merge due collezioni (live + cdx)

# Bulk operations
POST   /api/collections/{id}/urls/bulk-tag     → Tag multipli su URL selezionati
POST   /api/collections/{id}/urls/bulk-delete  → Rimozione di massa
POST   /api/collections/{id}/export            → Export collezione (JSON/CSV)
```

#### admin-service (:8006)

```
# Configurazione classificazione AT
GET    /api/tabella1                           → Schema tabella1 corrente (sezioni L1/L2)
PUT    /api/tabella1                           → Aggiorna schema tabella1
GET    /api/classification-rules               → Regole di matching (keyword, path patterns)
PUT    /api/classification-rules               → Aggiorna regole

# Template metadati
GET    /api/metadata-templates                 → Template per metadati utente (tag, categorie)
POST   /api/metadata-templates                 → Crea nuovo template
PUT    /api/metadata-templates/{id}            → Aggiorna template
DELETE /api/metadata-templates/{id}            → Elimina template

# Gestione sistema
GET    /api/jobs                               → Lista job in corso/completati
GET    /api/jobs/{id}                          → Dettaglio job con log
DELETE /api/jobs/{id}                          → Cancella/interrompi job
GET    /api/audit-log                          → Log di tutte le operazioni admin
GET    /api/system/health                      → Health aggregato di tutti i servizi
GET    /api/system/stats                       → Statistiche globali (collections, URLs, storage)
```

#### tree-service (:8009) — solo classificazione, no crawl

```
POST /api/classify                             → Classifica URL entries secondo d.lgs. 33/2013
  body: { entries: [{url, title, path_text}] }
  return: { results: [{url, at_section_l1, at_section_l2, confidence}] }

POST /api/build-tree                           → Costruisci albero AT da URL entries classificate
  body: { entries: [{url, at_section_l1, at_section_l2, kind, parent_url}] }
  return: { tree: TreeNode }

GET  /api/schema/tabella1                      → Schema tabella1 di riferimento
```

#### search-service (:8010)

```
POST /api/search                               → Ricerca full-text cross-collection
  body: { query, filters: {pa_id, source, mimetype, section_l1, date_range}, page, size }
  return: { hits, total, aggregations }

GET  /api/indices                              → Lista indici ES disponibili
GET  /api/indices/{name}/mapping               → Mapping di un indice
POST /api/aggregate                            → Aggregazioni custom (per dashboard)
```

#### analysis-service (:8011)

```
POST /api/analyze                              → Analisi AI di un documento (via URL)
  body: { url, archive_url, analysis_type: 'general' | 'bilancio' | 'schema' }
  return: { analysis_result }

POST /api/bilancio/parse                       → Parser deterministico bilancio
POST /api/schema/evaluate                      → Valutazione conformità schema ANAC
POST /api/batch-analyze                        → Analisi batch su selezione URL
```

---

## 5. Single Page Application

### 5.1 Stack tecnico

| Aspetto | Scelta |
|---------|--------|
| **Framework** | Angular 17 (standalone components, signals, lazy loading) |
| **UI Kit** | Angular Material + componenti custom |
| **State Management** | NgRx Signals / RxJS per stato reattivo |
| **Routing** | Angular Router con lazy-loaded feature modules |
| **HTTP** | HttpClient con interceptors per API Gateway |
| **Build** | Angular CLI + Docker multi-stage |

### 5.2 Struttura navigazione

```
┌────────────────────────────────────────────────────────────────────────┐
│  🏛 Piattaforma Trasparenza PA                          [👤 Admin]  │
├────────────────────────────────────────────────────────────────────────┤
│                                                                        │
│  Navigation:                                                           │
│  ┌──────────┐ ┌────────────┐ ┌──────────┐ ┌────────┐ ┌───────────┐  │
│  │ Dashboard │ │ Collezioni │ │ Esplora  │ │ Ricerca│ │ Admin  ⚙ │  │
│  └──────────┘ └────────────┘ └──────────┘ └────────┘ └───────────┘  │
│                                                                        │
└────────────────────────────────────────────────────────────────────────┘
```

### 5.3 Route map

```typescript
const routes: Routes = [
  // === AREA UTENTE ===
  { path: '',                    redirectTo: 'dashboard', pathMatch: 'full' },
  { path: 'dashboard',           loadComponent: () => DashboardPage },
  
  // Collezioni
  { path: 'collections',         loadComponent: () => CollectionListPage },
  { path: 'collections/new',     loadComponent: () => CollectionWizardPage },
  { path: 'collections/:id',     loadComponent: () => CollectionDetailPage,
    children: [
      { path: '',               redirectTo: 'urls', pathMatch: 'full' },
      { path: 'urls',           loadComponent: () => UrlListView },
      { path: 'tree',           loadComponent: () => TreeView },
      { path: 'stats',          loadComponent: () => StatsView },
      { path: 'timeline',       loadComponent: () => TimelineView },
      { path: 'rag',            loadComponent: () => RagChatView },
    ]
  },
  { path: 'collections/:id/urls/:urlId', loadComponent: () => UrlDetailPage },

  // Esplora PA
  { path: 'explore',             loadComponent: () => PaExplorerPage },
  { path: 'explore/:paId',       loadComponent: () => PaDetailPage },

  // Ricerca globale
  { path: 'search',              loadComponent: () => GlobalSearchPage },

  // === AREA ADMIN ===
  { path: 'admin',               loadComponent: () => AdminShellPage,
    children: [
      { path: '',               redirectTo: 'overview', pathMatch: 'full' },
      { path: 'overview',       loadComponent: () => AdminOverviewPage },
      { path: 'collections',    loadComponent: () => AdminCollectionsPage },
      { path: 'metadata',       loadComponent: () => AdminMetadataPage },
      { path: 'classification', loadComponent: () => AdminClassificationPage },
      { path: 'jobs',           loadComponent: () => AdminJobsPage },
      { path: 'audit',          loadComponent: () => AdminAuditPage },
      { path: 'system',         loadComponent: () => AdminSystemPage },
    ]
  },
];
```

### 5.4 Pagine principali

#### Dashboard

```
┌────────────────────────────────────────────────────────────────────────┐
│  Dashboard                                                             │
│                                                                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐ │
│  │  12          │  │  4.832      │  │  3           │  │  287 GB     │ │
│  │  Collezioni  │  │  URL totali │  │  Job attivi  │  │  Dati ES    │ │
│  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘ │
│                                                                        │
│  ┌─ Ultime collezioni ──────────────────────────────────┐             │
│  │ Comune di Roma — CDX 2024      │ 342 URL │ ready    │ [Apri]     │
│  │ Provincia di Milano — Live     │  89 URL │ ready    │ [Apri]     │
│  │ Regione Lazio — CDX+Live 2023  │ 567 URL │ enriching│ [Apri]     │
│  └───────────────────────────────────────────────────────┘             │
│                                                                        │
│  ┌─ Ricerca rapida PA ─────────────────────────────────┐              │
│  │ 🔍 [Cerca amministrazione...]              [Cerca]  │              │
│  └──────────────────────────────────────────────────────┘              │
└────────────────────────────────────────────────────────────────────────┘
```

#### Wizard nuova collezione

```
┌────────────────────────────────────────────────────────────────────────┐
│  Nuova Collezione  [Step 1/4]                                          │
│                                                                        │
│  ── Step 1: Seleziona PA ─────────────────────────────────────────     │
│  🔍 [Cerca...] → Suggerimenti IPA autocomplete                        │
│  PA selezionata: Comune di Roma (c_h501)                               │
│  URL Trasparenza: https://www.comune.roma.it/...  [Auto-detect ✓]     │
│                                                                        │
│  ── Step 2: Fonte dati ───────────────────────────────────────────     │
│  (●) Archivio CDX (Wayback Machine)                                   │
│  ( ) Crawl Live (BFS)                                                  │
│  ( ) Entrambi (merge)                                                  │
│  ( ) Manuale (upload lista URL)                                        │
│                                                                        │
│  ── Step 3: Parametri ────────────────────────────────────────────     │
│  Tipi file: [✓ PDF] [✓ DOCX] [✓ XLSX] [  CSV] [  PPTX]              │
│  Periodo CDX: [2020-01-01] → [2026-02-19]                             │
│  Limite URL: [500]                                                     │
│  Livello metadati: (●) CDX  ( ) CDX+HTTP  ( ) Completi                │
│                                                                        │
│  ── Step 4: Conferma ─────────────────────────────────────────────     │
│  Nome collezione: [Comune di Roma — CDX 2024]                          │
│                                                                        │
│                                      [Annulla]  [← Indietro]  [Crea] │
└────────────────────────────────────────────────────────────────────────┘
```

#### Dettaglio collezione

```
┌────────────────────────────────────────────────────────────────────────┐
│  📁 Comune di Roma — CDX 2024                    [Enrich] [Classifica]│
│  Stato: ready  │  342 URL  │  287 PDF, 32 DOCX, 23 XLSX  │  125 MB  │
│                                                                        │
│  ┌───────┐ ┌────────┐ ┌───────────┐ ┌────────┐ ┌──────────┐         │
│  │ URL   │ │ Albero │ │ Statistiche│ │Timeline│ │ RAG Chat │         │
│  │ List  │ │ AT     │ │            │ │        │ │          │         │
│  └───────┘ └────────┘ └───────────┘ └────────┘ └──────────┘         │
│                                                                        │
│  == Tab: URL List ==                                                   │
│  ┌─ Filtri ─────────────────────────────────────────────────────────┐ │
│  │ 🔍 [Cerca in URL o nome file...]  Tipo: [Tutti ▼]  Sez: [Tutte▼]│ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌─ Risultati: 342 URL ────────────────────────────────────────────┐ │
│  │ ☐ │ URL/Filename          │ Tipo │ Size  │ Sezione L1  │ Stato  │ │
│  │───│───────────────────────│──────│───────│─────────────│────────│ │
│  │ ☐ │ 📄 Statuto.pdf       │ PDF  │ 1.2MB │ Disposizioni│ ●ready │ │
│  │ ☐ │ 📄 Bilancio_2024.pdf │ PDF  │ 3.4MB │ Bilanci     │ ●ready │ │
│  │ ☐ │ 📄 OrgChart.xlsx     │ XLSX │ 0.8MB │ Organizz.   │ ○pend. │ │
│  │ ☐ │ 📄 Bandi_maggio.docx │ DOCX │ 2.1MB │ Bandi       │ ●ready │ │
│  │   │ ...                                                          │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  Azioni selezione: [🏷 Tag] [📊 Analizza] [🗑 Rimuovi] [📥 Export] │
└────────────────────────────────────────────────────────────────────────┘
```

#### Dettaglio URL Entry

```
┌────────────────────────────────────────────────────────────────────────┐
│  📄 Bilancio_preventivo_2024.pdf                                       │
│  ← Torna a collezione: Comune di Roma — CDX 2024                      │
│                                                                        │
│  ┌─ Identità ───────────────────────────────────────────────────────┐ │
│  │ URL originale:  https://www.comune.roma.it/docs/bilancio24.pdf   │ │
│  │ URL archivio:   https://web.archive.org/web/20240315/...         │ │
│  │ Tipo: file  │  MIME: application/pdf  │  Sezione: Bilanci > Prev.│ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌─ Metadati CDX ──────────┐  ┌─ Metadati HTTP ──────────────────┐  │
│  │ Timestamp: 20240315102233│  │ Content-Type: application/pdf    │  │
│  │ Digest:    SHA1:abc123.. │  │ Content-Length: 3.4 MB           │  │
│  │ Status:    200           │  │ Last-Modified: 2024-03-10        │  │
│  │ Length:    3,571,200      │  │ Server: Apache/2.4               │  │
│  └──────────────────────────┘  └──────────────────────────────────┘  │
│                                                                        │
│  ┌─ Metadati File ──────────────────────────────────────────────────┐ │
│  │ Pagine: 24  │  Titolo: "Bilancio di previsione 2024-2026"       │ │
│  │ Autore: Ufficio Ragioneria  │  Creato: 2024-02-28               │ │
│  │ Producer: Microsoft Word  │  Parole chiave: bilancio, 2024      │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌─ Metadati Utente (editabile) ────────────────────────────────── ┐ │
│  │ Tag: [bilancio] [2024] [preventivo] [+ Aggiungi]                │ │
│  │ Note: [                                              ]          │ │
│  │ Stato review:  ( ) Da verificare  (●) Verificato  ( ) Rifiutato│ │
│  │ Validità:      (●) Valido  ( ) Scaduto  ( ) Sostitutivo        │ │
│  │                                                      [Salva]    │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌─ Azioni ─────────────────────────────────────────────────────────┐ │
│  │ [👁 Anteprima Archivio]  [🤖 Analisi AI]  [📊 Analisi Bilancio]│ │
│  │ [💬 RAG Chat]  [📋 Valuta Schema ANAC]  [📥 Scarica]           │ │
│  └──────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Pagina di amministrazione

### 6.1 Funzionalità

La sezione **Admin** (`/admin/*`) è una area riservata della SPA accessibile tramite autenticazione. Comprende sei sottopagine:

#### 6.1.1 Overview

Dashboard amministrativa con:
- Stato salute di tutti i microservizi (health check aggregato)
- Metriche: collezioni totali, URL totali, spazio ES, richieste/minuto
- Grafico temporale: URL scoperte per giorno
- Alert: servizi down, job falliti, rate limit raggiunto

#### 6.1.2 Gestione Collezioni

```
┌────────────────────────────────────────────────────────────────────────┐
│  Admin > Gestione Collezioni                                           │
│                                                                        │
│  ┌─ Tutte le collezioni ────────────────────────────────────────────┐ │
│  │ Nome                     │ PA        │ URL  │ Stato    │ Azioni  │ │
│  │──────────────────────────│───────────│──────│──────────│─────────│ │
│  │ Roma CDX 2024            │ c_h501    │  342 │ ready    │ [⚙][🗑]│ │
│  │ Milano Live 2024         │ c_f205    │   89 │ ready    │ [⚙][🗑]│ │
│  │ Lazio CDX+Live 2023      │ r_lazio   │  567 │ enriching│ [⚙][⏹]│ │
│  │ Napoli CDX 2024          │ c_f839    │    0 │ error    │ [⚙][🔄]│ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  [+ Nuova collezione]  [📥 Import CSV]  [🧹 Pulizia collezioni vuote]│
└────────────────────────────────────────────────────────────────────────┘
```

- Panoramica su tutte le collezioni con filtri per stato, PA, fonte
- Azioni batch: ri-enrichment, ri-classificazione, eliminazione
- Import/Export collezioni in CSV/JSON
- Pulizia automatica (collezioni vuote, URL orfane, job stale)

#### 6.1.3 Gestione Metadati

```
┌────────────────────────────────────────────────────────────────────────┐
│  Admin > Gestione Metadati                                             │
│                                                                        │
│  ┌─ Template Metadati Utente ───────────────────────────────────────┐ │
│  │                                                                    │ │
│  │  Template "Bilancio":                                              │ │
│  │    Campi: [anno_riferimento: int] [tipo_bilancio: enum]           │ │
│  │           [approvato: bool] [importo_totale: currency]            │ │
│  │    Tag predefiniti: [bilancio] [ragioneria]                       │ │
│  │                                              [Modifica] [Elimina] │ │
│  │                                                                    │ │
│  │  Template "Atto normativo":                                        │ │
│  │    Campi: [numero_atto: string] [data_pubblicazione: date]        │ │
│  │           [in_vigore: bool] [sostituito_da: url]                  │ │
│  │    Tag predefiniti: [normativa] [delibera]                        │ │
│  │                                              [Modifica] [Elimina] │ │
│  │                                                                    │ │
│  │  [+ Nuovo template]                                                │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌─ Campi estraibili per MIME type ─────────────────────────────────┐ │
│  │  application/pdf:  [title, author, pages, creation_date, ...]     │ │
│  │  application/vnd..docx: [title, author, paragraphs, tables, ...]  │ │
│  │  application/vnd..xlsx: [sheets, rows_count, columns, ...]        │ │
│  │                                                   [Configura...]  │ │
│  └────────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘
```

- Definizione di **template metadati utente** per tipo di documento
- Configurazione dei campi estraibili per MIME type
- Gestione vocabolari controllati (enum values, tag predefiniti)
- Regole di validazione custom per metadati

#### 6.1.4 Classificazione AT

```
┌────────────────────────────────────────────────────────────────────────┐
│  Admin > Classificazione d.lgs. 33/2013                                │
│                                                                        │
│  ┌─ Schema Tabella 1 ──────────────────────────────────────────────┐  │
│  │  L1: Disposizioni generali                                       │  │
│  │    L2: Atti generali                                              │  │
│  │      Keywords: [statuto, regolamento, atto, decreto, ordinanza]  │  │
│  │      Path patterns: [/disposizioni/, /atti-generali/]            │  │
│  │    L2: Oneri informativi per cittadini e imprese                  │  │
│  │      Keywords: [oneri, modulistica, procedimenti]                │  │
│  │      Path patterns: [/oneri/, /modulistica/]                     │  │
│  │  L1: Organizzazione                                               │  │
│  │    L2: Titolari di incarichi politici                             │  │
│  │      Keywords: [giunta, sindaco, assessore, consigliere]         │  │
│  │      Path patterns: [/organi-politici/, /giunta/]                │  │
│  │  ...                                                              │  │
│  │                                                                    │  │
│  │  [+ Aggiungi L1]  [Importa da JSON]  [Reset predefinito]         │  │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌─ Test classificazione ───────────────────────────────────────────┐  │
│  │  URL: [https://example.com/bilancio-preventivo-2024.pdf]          │  │
│  │  Risultato: L1=Bilanci → L2=Bilancio preventivo (confidence: 92%)│  │
│  └────────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘
```

- Editing interattivo dello schema tabella1 (sezioni L1/L2)
- Gestione keyword e path patterns per ciascuna sezione
- Tool di test: inserisci un URL e vedi come verrebbe classificato
- Import/Export dello schema completo in JSON

#### 6.1.5 Job Monitor

```
┌────────────────────────────────────────────────────────────────────────┐
│  Admin > Job Monitor                                                   │
│                                                                        │
│  ┌─ Job attivi ─────────────────────────────────────────────────────┐ │
│  │ ID      │ Tipo         │ Collezione      │ Progresso  │ Azioni  │ │
│  │─────────│──────────────│─────────────────│────────────│─────────│ │
│  │ j-001   │ CDX Discover │ Roma CDX 2024   │ ███████░ 87%│ [⏹ Stop]│ │
│  │ j-002   │ HTTP Enrich  │ Lazio CDX 2023  │ ████░░░░ 52%│ [⏹ Stop]│ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌─ Job recenti ────────────────────────────────────────────────────┐ │
│  │ j-000   │ File Enrich  │ Milano Live 2024│ ✓ completato│ [📋 Log]│ │
│  │ j-999   │ CDX Discover │ Napoli CDX 2024 │ ✗ errore    │ [📋 Log]│ │
│  └──────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────────────────────────┘
```

#### 6.1.6 Audit Log

Log completo di tutte le operazioni con filtri per utente, tipo operazione, periodo.

---

## 7. Modello dati — URL Collection

### 7.1 Indice Elasticsearch: `url-collections`

```json
{
  "mappings": {
    "properties": {
      "id":           { "type": "keyword" },
      "pa_id":        { "type": "keyword" },
      "pa_name":      { "type": "text", "fields": { "keyword": { "type": "keyword" } } },
      "name":         { "type": "text", "fields": { "keyword": { "type": "keyword" } } },
      "root_url":     { "type": "keyword" },
      "source":       { "type": "keyword" },
      "status":       { "type": "keyword" },
      "created_at":   { "type": "date" },
      "updated_at":   { "type": "date" },
      "created_by":   { "type": "keyword" },
      "stats": {
        "type": "object",
        "properties": {
          "total_urls":       { "type": "integer" },
          "total_size_bytes": { "type": "long" },
          "by_mimetype":      { "type": "flattened" },
          "by_section_l1":    { "type": "flattened" },
          "by_enrichment":    { "type": "flattened" }
        }
      },
      "config": {
        "type": "object",
        "properties": {
          "file_types":      { "type": "keyword" },
          "scan_mode":       { "type": "keyword" },
          "metadata_level":  { "type": "keyword" },
          "date_from":       { "type": "date" },
          "date_to":         { "type": "date" },
          "url_limit":       { "type": "integer" }
        }
      }
    }
  }
}
```

### 7.2 Indice Elasticsearch: `url-entries`

```json
{
  "mappings": {
    "properties": {
      "id":              { "type": "keyword" },
      "collection_id":   { "type": "keyword" },
      "original_url":    { "type": "keyword" },
      "archive_url":     { "type": "keyword" },
      "kind":            { "type": "keyword" },
      "parent_url":      { "type": "keyword" },
      "depth":           { "type": "integer" },
      "filename":        { "type": "text", "fields": { "keyword": { "type": "keyword" } } },
      "extension":       { "type": "keyword" },

      "cdx_metadata": {
        "type": "object",
        "properties": {
          "timestamp":    { "type": "keyword" },
          "mimetype":     { "type": "keyword" },
          "statuscode":   { "type": "keyword" },
          "digest":       { "type": "keyword" },
          "length":       { "type": "long" }
        }
      },

      "http_metadata": {
        "type": "object",
        "properties": {
          "content_type":      { "type": "keyword" },
          "content_length":    { "type": "long" },
          "last_modified":     { "type": "date", "ignore_malformed": true },
          "server":            { "type": "keyword" },
          "resolved_filename": { "type": "keyword" }
        }
      },

      "file_metadata": {
        "type": "object",
        "properties": {
          "title":          { "type": "text", "fields": { "keyword": { "type": "keyword" } } },
          "author":         { "type": "text", "fields": { "keyword": { "type": "keyword" } } },
          "pages":          { "type": "integer" },
          "words":          { "type": "integer" },
          "creation_date":  { "type": "date", "ignore_malformed": true },
          "producer":       { "type": "keyword" },
          "keywords":       { "type": "keyword" },
          "sheets":         { "type": "keyword" },
          "tables_count":   { "type": "integer" },
          "extra":          { "type": "flattened" }
        }
      },

      "structure_metadata": {
        "type": "object",
        "properties": {
          "at_section_l1":  { "type": "keyword" },
          "at_section_l2":  { "type": "keyword" },
          "confidence":     { "type": "float" },
          "match_method":   { "type": "keyword" },
          "path_text":      { "type": "text", "fields": { "keyword": { "type": "keyword" } } }
        }
      },

      "user_metadata": {
        "type": "object",
        "properties": {
          "tags":           { "type": "keyword" },
          "notes":          { "type": "text" },
          "review_status":  { "type": "keyword" },
          "validity":       { "type": "keyword" },
          "custom_fields":  { "type": "flattened" },
          "updated_by":     { "type": "keyword" },
          "updated_at":     { "type": "date" }
        }
      },

      "enrichment_status": {
        "type": "object",
        "properties": {
          "cdx":       { "type": "keyword" },
          "http":      { "type": "keyword" },
          "file":      { "type": "keyword" },
          "structure": { "type": "keyword" }
        }
      },

      "discovered_at":  { "type": "date" },
      "job_id":         { "type": "keyword" }
    }
  }
}
```

### 7.3 Indice Elasticsearch: `admin-config`

```json
{
  "mappings": {
    "properties": {
      "config_type":   { "type": "keyword" },
      "config_key":    { "type": "keyword" },
      "config_value":  { "type": "object", "enabled": true },
      "updated_at":    { "type": "date" },
      "updated_by":    { "type": "keyword" }
    }
  }
}
```

Contiene: schema tabella1, regole di classificazione, template metadati, vocabolari.

### 7.4 PostgreSQL (solo per audit e sessioni)

```sql
-- Audit log
CREATE TABLE audit_log (
    id          BIGSERIAL PRIMARY KEY,
    timestamp   TIMESTAMPTZ NOT NULL DEFAULT now(),
    user_id     VARCHAR(100),
    action      VARCHAR(50) NOT NULL,     -- CREATE, UPDATE, DELETE, DISCOVER, ENRICH, CLASSIFY
    resource    VARCHAR(50) NOT NULL,     -- collection, url_entry, config
    resource_id VARCHAR(200),
    details     JSONB,
    ip_address  INET
);

-- Job tracking
CREATE TABLE jobs (
    id          VARCHAR(50) PRIMARY KEY,
    type        VARCHAR(50) NOT NULL,     -- cdx_discover, http_enrich, file_enrich, classify
    collection_id VARCHAR(50),
    status      VARCHAR(20) NOT NULL,     -- running, completed, failed, cancelled
    progress    INTEGER DEFAULT 0,        -- 0-100
    total_items INTEGER,
    processed   INTEGER DEFAULT 0,
    errors      INTEGER DEFAULT 0,
    started_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    finished_at TIMESTAMPTZ,
    log         TEXT[]
);
```

---

## 8. Flusso utente integrato

### Scenario: Creazione e analisi di una URL Collection CDX

```
Passo 1 — DASHBOARD
─────────────────────────────────────────────────────────────
L'utente apre la SPA Angular → Dashboard con metriche e ricerca rapida PA.
Clicca [+ Nuova collezione].

Passo 2 — WIZARD: SELEZIONE PA
─────────────────────────────────────────────────────────────
SPA chiama: GET /api/ipa/search?q=Comune+di+Roma
→ ipa-service interroga IPA via CKAN
→ L'utente seleziona "Comune di Roma" (c_h501)
SPA chiama: GET /api/ipa/c_h501/transparency-url
→ ipa-service scopre URL trasparenza automaticamente
→ Risultato: https://www.comune.roma.it/web/it/amministrazione-trasparente.page

Passo 3 — WIZARD: CONFIGURAZIONE
─────────────────────────────────────────────────────────────
L'utente configura:
  - Fonte: Archivio CDX
  - Tipi file: PDF, DOCX, XLSX
  - Periodo: 2020–2026
  - Limite: 500 URL
  - Livello metadati: CDX + HTTP

Passo 4 — CREAZIONE COLLEZIONE
─────────────────────────────────────────────────────────────
SPA chiama: POST /api/collections/
  body: { pa_id: "c_h501", name: "Roma CDX 2024", root_url: "...", source: "cdx", config: {...} }
→ collection-service crea la collezione (status: "discovering")
→ collection-service chiama POST /api/cdx/discover per scoprire gli URL
   → cdx-service esegue query CDX API con rate limiter
   → cdx-service restituisce 342 URL entries grezze
→ collection-service indicizza le URL entries in ES (indice: url-entries)
→ collezione passa a status: "discovered"
→ SPA riceve websocket/SSE update e aggiorna la UI

Passo 5 — ENRICHMENT (automatico o su richiesta)
─────────────────────────────────────────────────────────────
SPA chiama: POST /api/collections/{id}/enrich
→ collection-service crea job di enrichment
→ Chiama metadata-service in batch:
   - POST /api/metadata/enrich/http → metadati HTTP per ogni URL (rate limited)
   - POST /api/metadata/enrich/file → metadati file-internal (solo se config dice "completi")
→ collection-service aggiorna ogni URL entry con i nuovi metadati
→ collezione passa a status: "enriched"

Passo 6 — CLASSIFICAZIONE d.lgs. 33/2013
─────────────────────────────────────────────────────────────
SPA chiama: POST /api/collections/{id}/classify
→ collection-service carica le URL entries
→ Chiama tree-service: POST /api/tree/classify
   → tree-service applica _match_tabella1() (path matching + keyword fallback)
   → Ritorna classificazione L1/L2 per ogni URL con confidence score
→ collection-service aggiorna structure_metadata di ogni URL entry
→ collezione passa a status: "ready"

Passo 7 — NAVIGAZIONE AD ALBERO
─────────────────────────────────────────────────────────────
SPA apre tab "Albero AT" della collezione.
SPA chiama: GET /api/collections/{id}/tree
→ collection-service carica URL entries classificate
→ Chiama tree-service: POST /api/tree/build-tree
→ Ritorna albero navigabile con sezioni L1/L2 e file:

  📁 Disposizioni generali (12 URL)
    📁 Atti generali (5)
      📄 Statuto.pdf       [CDX] [2024-03-15] [1.2 MB]
      📄 Regolamento.pdf   [CDX] [2023-11-20] [0.8 MB]
  📁 Bilanci (24 URL)
    📁 Bilancio preventivo (15)
      📄 Bilancio_2024.pdf [CDX] [2024-02-28] [3.4 MB]

Passo 8 — DETTAGLIO E AZIONI SU FILE
─────────────────────────────────────────────────────────────
L'utente clicca su "Bilancio_2024.pdf" → Pagina dettaglio URL entry.
Vede tutti i livelli di metadati (CDX, HTTP, File, Struttura, Utente).
Può:
  a) Aprire l'anteprima dall'archivio Wayback
  b) Lanciare analisi AI: POST /api/analysis/analyze
  c) Avviare RAG chat sul documento: POST /api/rag/session
  d) Aggiungere tag/note: PUT /api/collections/{id}/urls/{urlId}
  e) Valutare conformità schema ANAC: POST /api/analysis/schema/evaluate

Passo 9 — GESTIONE DA ADMIN
─────────────────────────────────────────────────────────────
L'admin accede a /admin:
  - Vede stato salute di tutti i servizi
  - Gestisce le collezioni (ri-enrichment, eliminazione, merge)
  - Configura template metadati (es. aggiunge campo "anno_bilancio")
  - Modifica le regole di classificazione (nuove keyword, path patterns)
  - Monitora job in corso e log di audit
```

---

## 9. Dettaglio microservizi

### 9.1 ipa-service (Python/FastAPI :8001)

```
ipa-service/
├── Dockerfile
├── requirements.txt
├── src/
│   ├── main.py               ← FastAPI app
│   ├── ipa_client.py         ← Client CKAN IPA (da ipa.py esistente)
│   ├── transparency_finder.py ← Discovery URL trasparenza (da ipa.py)
│   └── models.py
```

**Origine**: estratto da `pt-scraper-bfs/ipa.py` (460 righe).
**Responsabilità unica**: tutto ciò che riguarda l'Indice PA: ricerca, dettaglio, discovery URL trasparenza.
**Database**: Redis (cache IPA, TTL 24h).

### 9.2 crawl-service (Python/FastAPI :8002)

```
crawl-service/
├── Dockerfile
├── requirements.txt
├── src/
│   ├── main.py
│   ├── bfs_crawler.py        ← BFS engine (da crawler.py esistente)
│   ├── crawl4ai_client.py    ← Client crawl4ai
│   └── models.py
```

**Origine**: estratto da `tree-service/src/crawler.py` (713 righe).
**Responsabilità unica**: eseguire crawl BFS live di un sito PA e produrre una lista grezza di URL scoperti.
**Interazione**: produce URL entries che collection-service indicizza.
**Database**: Redis (coda BFS, stato crawl, circuit breaker).

### 9.3 cdx-service (Python/FastAPI :8003)

```
cdx-service/
├── Dockerfile
├── requirements.txt
├── src/
│   ├── main.py
│   ├── cdx_client.py         ← Query CDX API dirette (da api_handler.py)
│   ├── rate_limiter.py       ← RateLimiter thread-safe (da api_handler.py)
│   ├── deduplicator.py       ← Deduplicazione per URL/digest
│   └── models.py
├── waybackpy/                 ← Framework waybackpy v3.0.6
```

**Origine**: estratto da `wayback_fullstack/backend/api_handler.py` (485 righe).
**Responsabilità unica**: interagire con la Wayback Machine CDX API per scoprire URL archiviati con filtri MIME, date, path.
**Caratteristiche chiave**:
- Query CDX HTTP dirette a `web.archive.org/cdx/search/cdx` (non usa la libreria waybackpy per CDX, che è meno flessibile)
- Rate limiter configurabile (default: 12 req/min, 5s delay inter-richiesta)
- Deduplicazione per URL (mantiene lo snapshot più recente)
- Paginazione con `resumeKey` per grandi set di risultati
- Supporto filtri MIME multipli
**Database**: nessuno (stateless).

### 9.4 metadata-service (Python/FastAPI :8004)

```
metadata-service/
├── Dockerfile
├── requirements.txt
├── src/
│   ├── main.py
│   ├── http_extractor.py     ← HEAD request, risoluzione filename
│   ├── file_extractor.py     ← Parser multi-formato (da FILE_EXTRACTOR_SPEC.md)
│   ├── parsers/
│   │   ├── pdf_parser.py     ← pypdf
│   │   ├── docx_parser.py    ← python-docx
│   │   ├── xlsx_parser.py    ← openpyxl
│   │   ├── pptx_parser.py    ← python-pptx
│   │   ├── csv_parser.py
│   │   ├── xml_parser.py
│   │   └── json_parser.py
│   ├── rate_limiter.py       ← Rate limiter condiviso con cdx-service
│   └── models.py
```

**Origine**: nuovo, basato su `FILE_EXTRACTOR_SPEC.md` (1152 righe di specifica).
**Responsabilità unica**: data una lista di URL (con archive_url opzionale), estrarre metadati HTTP e/o file-internal.
**Tre livelli di estrazione**:
1. **HTTP**: HEAD request → content-type, content-length, last-modified, server, resolved filename
2. **File**: download + parsing → titolo, autore, pagine, fogli, tabelle, parole chiave
3. **Extra**: informazioni specifiche per tipo (es. campi form PDF, commenti Excel)
**Librerie**: `pypdf`, `python-docx`, `openpyxl`, `python-pptx`, `httpx`

### 9.5 collection-service (Python/FastAPI :8005) — orchestratore

```
collection-service/
├── Dockerfile
├── requirements.txt
├── src/
│   ├── main.py
│   ├── collection_manager.py  ← CRUD collezioni
│   ├── url_entry_manager.py   ← CRUD URL entries
│   ├── orchestrator.py        ← Coordina discover/enrich/classify
│   ├── job_manager.py         ← Gestione job asincroni
│   ├── merge_engine.py        ← Merge collezioni live+cdx
│   ├── es_client.py           ← Client Elasticsearch
│   └── models.py
```

**Origine**: nuovo (orchestratore centrale).
**Responsabilità unica**: gestire il ciclo di vita delle URL Collections e URL Entries, orchestrando i microservizi di discovery (cdx-service, crawl-service), enrichment (metadata-service) e classificazione (tree-service).
**Database**: Elasticsearch (indici `url-collections`, `url-entries`), PostgreSQL (tabella `jobs`).
**Pattern**: saga pattern — ogni operazione (discover → enrich → classify) è un job tracciabile con rollback in caso di errore.

### 9.6 admin-service (Python/FastAPI :8006)

```
admin-service/
├── Dockerfile
├── requirements.txt
├── src/
│   ├── main.py
│   ├── config_manager.py      ← CRUD configurazioni in ES
│   ├── tabella1_manager.py    ← Gestione schema tabella1
│   ├── template_manager.py    ← Template metadati utente
│   ├── health_aggregator.py   ← Health check di tutti i servizi
│   ├── audit_logger.py        ← Scrittura audit log in PostgreSQL
│   └── models.py
```

**Origine**: nuovo.
**Responsabilità unica**: gestione configurazioni del sistema, template metadati, schema di classificazione, audit.
**Database**: Elasticsearch (indice `admin-config`), PostgreSQL (tabella `audit_log`).

### 9.7 tree-service (Python/FastAPI :8009) — solo classificazione

```
tree-service/
├── Dockerfile
├── requirements.txt
├── src/
│   ├── main.py
│   ├── classifier.py          ← _match_tabella1() riadattato
│   ├── tree_builder.py        ← Costruzione albero AT da URL entries
│   ├── tabella1_schema.py     ← Definizione sezioni L1/L2
│   └── models.py
```

**Origine**: evoluto dal tree-service esistente, **senza più il crawler** (ora in crawl-service).
**Responsabilità unica**: classificare URL entries secondo d.lgs. 33/2013 e costruire alberi navigabili.
**Nota**: la logica `_match_tabella1()` e `_build_tree_tabella1_from_nav_docs()` sono qui, riadattate per lavorare con URL entries invece di nav docs grezzi.
**Database**: nessuno (stateless — legge schema da admin-service via API).

### 9.8 search-service (Java/Spring Boot :8010)

```
search-service/
├── Dockerfile
├── pom.xml
├── src/main/java/.../
│   ├── SearchApplication.java
│   ├── controller/
│   │   ├── SearchController.java         ← POST /api/search
│   │   └── IndexController.java          ← GET /api/indices
│   ├── service/
│   │   ├── ElasticsearchService.java     ← Query ES dinamiche
│   │   └── AggregationService.java       ← Aggregazioni per dashboard
│   └── model/
│       └── SearchResult.java
```

**Origine**: evoluto da `document-manager-ms`, mantenendo solo la parte di ricerca ES. Elimina il CRUD PostgreSQL/documenti interni — si concentra solo su ricerca full-text e aggregazioni sugli indici ES delle URL Collections.
**Responsabilità unica**: ricerca full-text cross-collection su Elasticsearch, aggregazioni per dashboard e filtri avanzati (per MIME, sezione AT, data, PA).
**Database**: Elasticsearch (read-only su indici `url-entries`, `url-collections`).

### 9.9 analysis-service (Python/FastAPI :8011)

```
analysis-service/
├── Dockerfile
├── requirements.txt
├── src/
│   ├── main.py
│   ├── ai_analyzer.py         ← Analisi AI generica (da api.py esistente)
│   ├── bilancio_parser.py     ← Parser deterministico bilanci (da api.py)
│   ├── schema_evaluator.py    ← Conformità JSON Schema ANAC (da api.py)
│   └── models.py
```

**Origine**: estratto da `pt-scraper-bfs/api.py` (endpoint `/api/analyze`, `/api/bilanci/*`, `/api/publishing/*`).
**Responsabilità unica**: analisi AI di documenti, parsing bilanci, valutazione conformità.
**Dipendenze**: llm-gateway per le chiamate LLM.

### 9.10 spa-frontend (Angular :4200)

```
spa-frontend/
├── Dockerfile                   ← Multi-stage: build Angular + serve con Nginx
├── angular.json
├── package.json
├── nginx.conf                   ← Serve SPA con fallback su index.html
├── src/
│   ├── app/
│   │   ├── core/
│   │   │   ├── services/       ← Un service per microservizio backend
│   │   │   │   ├── ipa.service.ts
│   │   │   │   ├── cdx.service.ts
│   │   │   │   ├── collection.service.ts
│   │   │   │   ├── metadata.service.ts
│   │   │   │   ├── search.service.ts
│   │   │   │   ├── admin.service.ts
│   │   │   │   ├── tree.service.ts
│   │   │   │   ├── rag.service.ts
│   │   │   │   └── analysis.service.ts
│   │   │   ├── interceptors/
│   │   │   │   └── api-prefix.interceptor.ts  ← Prefissa tutte le call con /api/
│   │   │   ├── guards/
│   │   │   │   └── admin.guard.ts
│   │   │   └── models/
│   │   │       ├── url-collection.model.ts
│   │   │       ├── url-entry.model.ts
│   │   │       └── ...
│   │   ├── features/
│   │   │   ├── dashboard/
│   │   │   │   └── dashboard.page.ts
│   │   │   ├── collections/
│   │   │   │   ├── collection-list.page.ts
│   │   │   │   ├── collection-wizard.page.ts
│   │   │   │   ├── collection-detail.page.ts
│   │   │   │   ├── url-list.view.ts
│   │   │   │   ├── tree.view.ts
│   │   │   │   ├── stats.view.ts
│   │   │   │   ├── timeline.view.ts
│   │   │   │   ├── rag-chat.view.ts
│   │   │   │   └── url-detail.page.ts
│   │   │   ├── explore/
│   │   │   │   ├── pa-explorer.page.ts
│   │   │   │   └── pa-detail.page.ts
│   │   │   ├── search/
│   │   │   │   └── global-search.page.ts
│   │   │   └── admin/
│   │   │       ├── admin-shell.page.ts
│   │   │       ├── admin-overview.page.ts
│   │   │       ├── admin-collections.page.ts
│   │   │       ├── admin-metadata.page.ts
│   │   │       ├── admin-classification.page.ts
│   │   │       ├── admin-jobs.page.ts
│   │   │       ├── admin-audit.page.ts
│   │   │       └── admin-system.page.ts
│   │   └── shared/
│   │       ├── components/
│   │       │   ├── tree-viewer/
│   │       │   ├── metadata-panel/
│   │       │   ├── url-table/
│   │       │   ├── tag-editor/
│   │       │   └── job-progress/
│   │       └── pipes/
│   │           ├── filesize.pipe.ts
│   │           ├── timestamp.pipe.ts
│   │           └── truncate.pipe.ts
│   └── environments/
```

**Origine**: evoluto da `document-manager-mf`, con struttura completamente riprogettata.
**Responsabilità unica**: unica interfaccia utente per l'intera piattaforma.
**Principi**:
- Standalone components (Angular 17+)
- Lazy loading per ogni feature module
- Un Angular service per ogni microservizio backend
- Tutte le chiamate API passano attraverso l'API Gateway (prefisso `/api/`)
- Design responsive, Italian locale

---

## 10. Infrastruttura Docker

### Docker-compose unificato

```yaml
name: pt-transparency-platform

services:
  # ═══════════════════════════════════════════════════
  # INFRASTRUTTURA
  # ═══════════════════════════════════════════════════
  
  elasticsearch:
    image: docker.elastic.co/elasticsearch/elasticsearch:8.17.0
    environment:
      discovery.type: single-node
      xpack.security.enabled: "false"
      http.cors.enabled: "true"
      http.cors.allow-origin: "*"
      ES_JAVA_OPTS: -Xms1g -Xmx1g
    ports: ["9200:9200"]
    volumes: [es_data:/usr/share/elasticsearch/data]
    networks: [platform]
    healthcheck:
      test: ["CMD-SHELL", "curl -fsS http://127.0.0.1:9200/_cluster/health?wait_for_status=yellow"]
      interval: 10s
      timeout: 5s
      retries: 60
      start_period: 8m

  redis:
    image: redis:7-alpine
    command: ["redis-server", "--appendonly", "yes"]
    volumes: [redis_data:/data]
    networks: [platform]

  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: platform
      POSTGRES_USER: platform
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:-platform_secret}
    volumes: [postgres_data:/var/lib/postgresql/data]
    networks: [platform]

  ollama:
    image: ollama/ollama:latest
    environment: { OLLAMA_HOST: "0.0.0.0:11434" }
    volumes: [ollama_data:/root/.ollama]
    networks: [platform]

  crawl4ai:
    image: unclecode/crawl4ai:latest
    shm_size: "1gb"
    networks: [platform]

  # ═══════════════════════════════════════════════════
  # API GATEWAY + SPA
  # ═══════════════════════════════════════════════════
  
  api-gateway:
    image: nginx:alpine
    ports: ["80:80"]
    volumes:
      - ./api-gateway/nginx.conf:/etc/nginx/conf.d/default.conf:ro
    networks: [platform]
    depends_on:
      - spa-frontend
      - ipa-service
      - cdx-service
      - collection-service
      - metadata-service
      - admin-service
      - tree-service
      - search-service
      - rag-service
      - analysis-service

  spa-frontend:
    build: ./spa-frontend
    networks: [platform]

  # ═══════════════════════════════════════════════════
  # DOMINIO PA
  # ═══════════════════════════════════════════════════
  
  ipa-service:
    build: ./ipa-service
    environment:
      REDIS_URL: redis://redis:6379/1
    networks: [platform]
    depends_on: [redis]

  crawl-service:
    build: ./crawl-service
    environment:
      CRAWL4AI_URL: http://crawl4ai:11235
      REDIS_URL: redis://redis:6379/2
    networks: [platform]
    depends_on: [redis, crawl4ai]

  tree-service:
    build: ./tree-service
    environment:
      ADMIN_SERVICE_URL: http://admin-service:8006
    networks: [platform]

  # ═══════════════════════════════════════════════════
  # DOMINIO CDX / WAYBACK
  # ═══════════════════════════════════════════════════
  
  cdx-service:
    build: ./cdx-service
    environment:
      RATE_LIMIT_REQUESTS: "12"
      RATE_LIMIT_DELAY: "5.0"
    networks: [platform]

  metadata-service:
    build: ./metadata-service
    environment:
      RATE_LIMIT_REQUESTS: "12"
      RATE_LIMIT_DELAY: "5.0"
    networks: [platform]

  # ═══════════════════════════════════════════════════
  # DOMINIO DOCS / COLLEZIONI
  # ═══════════════════════════════════════════════════
  
  collection-service:
    build: ./collection-service
    environment:
      ELASTICSEARCH_URL: http://elasticsearch:9200
      POSTGRES_URL: postgresql://platform:${POSTGRES_PASSWORD:-platform_secret}@postgres:5432/platform
      CDX_SERVICE_URL: http://cdx-service:8003
      CRAWL_SERVICE_URL: http://crawl-service:8002
      METADATA_SERVICE_URL: http://metadata-service:8004
      TREE_SERVICE_URL: http://tree-service:8009
      REDIS_URL: redis://redis:6379/3
    networks: [platform]
    depends_on: [elasticsearch, postgres, redis]

  admin-service:
    build: ./admin-service
    environment:
      ELASTICSEARCH_URL: http://elasticsearch:9200
      POSTGRES_URL: postgresql://platform:${POSTGRES_PASSWORD:-platform_secret}@postgres:5432/platform
      IPA_SERVICE_URL: http://ipa-service:8001
      CDX_SERVICE_URL: http://cdx-service:8003
      COLLECTION_SERVICE_URL: http://collection-service:8005
      METADATA_SERVICE_URL: http://metadata-service:8004
      TREE_SERVICE_URL: http://tree-service:8009
      SEARCH_SERVICE_URL: http://search-service:8010
      RAG_SERVICE_URL: http://rag-service:8007
      ANALYSIS_SERVICE_URL: http://analysis-service:8011
    networks: [platform]
    depends_on: [elasticsearch, postgres]

  search-service:
    build: ./search-service
    environment:
      ELASTICSEARCH_URIS: http://elasticsearch:9200
    networks: [platform]
    depends_on: [elasticsearch]

  # ═══════════════════════════════════════════════════
  # DOMINIO AI
  # ═══════════════════════════════════════════════════
  
  llm-gateway:
    build: ./llm-gateway
    env_file: [.llm.env]
    environment:
      OLLAMA_API_BASE_URL: http://ollama:11434/v1
    networks: [platform]
    depends_on: [ollama]

  rag-service:
    build: ./rag-service
    environment:
      ELASTICSEARCH_URL: http://elasticsearch:9200
      LLM_GATEWAY_URL: http://llm-gateway:8008
    networks: [platform]
    depends_on: [elasticsearch, llm-gateway]

  analysis-service:
    build: ./analysis-service
    environment:
      LLM_GATEWAY_URL: http://llm-gateway:8008
    networks: [platform]
    depends_on: [llm-gateway]

networks:
  platform:
    driver: bridge

volumes:
  es_data:
  redis_data:
  postgres_data:
  ollama_data:
```

### Mappa porte (solo API Gateway esposta)

| Servizio | Porta interna | Esposta | Note |
|----------|:------------:|:-------:|------|
| **api-gateway** | 80 | **:80** | **Unico punto di ingresso** |
| spa-frontend | 4200 | — | Solo via gateway (`/`) |
| ipa-service | 8001 | — | Solo via gateway (`/api/ipa/`) |
| crawl-service | 8002 | — | Solo via gateway (`/api/crawl/`) |
| cdx-service | 8003 | — | Solo via gateway (`/api/cdx/`) |
| metadata-service | 8004 | — | Solo via gateway (`/api/metadata/`) |
| collection-service | 8005 | — | Solo via gateway (`/api/collections/`) |
| admin-service | 8006 | — | Solo via gateway (`/api/admin/`) |
| rag-service | 8007 | — | Solo via gateway (`/api/rag/`) |
| llm-gateway | 8008 | — | Solo inter-servizi |
| tree-service | 8009 | — | Solo via gateway (`/api/tree/`) |
| search-service | 8010 | — | Solo via gateway (`/api/search/`) |
| analysis-service | 8011 | — | Solo via gateway (`/api/analysis/`) |
| elasticsearch | 9200 | :9200 (dev) | Da rimuovere in produzione |
| redis | 6379 | — | Solo inter-servizi |
| postgres | 5432 | — | Solo inter-servizi |
| ollama | 11434 | — | Solo inter-servizi |
| crawl4ai | 11235 | — | Solo inter-servizi |

In produzione: **solo porta 80/443 (HTTPS) esposta al browser**.

---

## 11. Piano di implementazione

### Fase 0 — Setup infrastruttura (1 settimana)

| # | Task | Giorni | Dipendenze |
|---|------|--------|------------|
| 0.1 | Docker-compose unificato con tutti i servizi stub | 1 | — |
| 0.2 | API Gateway Nginx con routing per tutti i prefissi | 0.5 | 0.1 |
| 0.3 | Creazione indici ES (`url-collections`, `url-entries`, `admin-config`) | 0.5 | 0.1 |
| 0.4 | Schema PostgreSQL (audit_log, jobs) | 0.5 | 0.1 |
| 0.5 | Template progetto Angular SPA (routing, services, interceptors) | 1 | — |
| 0.6 | CI/CD pipeline per build multi-container | 1 | 0.1 |

### Fase 1 — Servizi core (2 settimane)

| # | Task | Giorni | Dipendenze |
|---|------|--------|------------|
| 1.1 | **ipa-service**: estrazione da pt-scraper-bfs/ipa.py | 1 | 0.1 |
| 1.2 | **cdx-service**: estrazione da wayback_fullstack + rate limiter | 2 | 0.1 |
| 1.3 | **metadata-service**: HTTP extractor + file parsers (PDF, DOCX, XLSX) | 3 | 0.1 |
| 1.4 | **tree-service**: refactoring — solo classificazione, no crawl | 1.5 | 0.1 |
| 1.5 | **crawl-service**: estrazione crawler BFS | 1.5 | 0.1 |
| 1.6 | Test di ogni servizio in isolamento | 1 | 1.1-1.5 |

### Fase 2 — Orchestrazione e persistenza (1.5 settimane)

| # | Task | Giorni | Dipendenze |
|---|------|--------|------------|
| 2.1 | **collection-service**: CRUD collezioni + URL entries | 2 | 0.3 |
| 2.2 | **collection-service**: orchestratore discover/enrich/classify | 2 | 2.1, Fase 1 |
| 2.3 | **collection-service**: job manager asincrono | 1 | 2.1 |
| 2.4 | **admin-service**: config manager + template metadati | 1.5 | 0.3, 0.4 |
| 2.5 | **search-service**: ricerca cross-collection + aggregazioni | 1 | 0.3 |
| 2.6 | Test integrazione completa backend | 1 | 2.1-2.5 |

### Fase 3 — SPA Angular — Area utente (2 settimane)

| # | Task | Giorni | Dipendenze |
|---|------|--------|------------|
| 3.1 | Dashboard page + layout navigazione | 1.5 | 0.5 |
| 3.2 | Collection wizard (4 step: PA → fonte → config → conferma) | 2 | 3.1 |
| 3.3 | Collection detail: tab URL List + filtri + azioni batch | 2 | 3.1 |
| 3.4 | Collection detail: tab Albero AT (tree viewer component) | 1.5 | 3.3 |
| 3.5 | URL detail page: tutti i livelli metadati + azioni | 1.5 | 3.3 |
| 3.6 | Global search page + PA explorer | 1 | 3.1 |
| 3.7 | RAG Chat view integrata | 1 | 3.4 |

### Fase 4 — SPA Angular — Area admin (1.5 settimane)

| # | Task | Giorni | Dipendenze |
|---|------|--------|------------|
| 4.1 | Admin shell + overview (health aggregato, metriche) | 1 | 3.1, 2.4 |
| 4.2 | Admin: gestione collezioni (bulk operations, cleanup) | 1 | 4.1 |
| 4.3 | Admin: gestione metadati (template editor, vocabolari) | 1.5 | 4.1 |
| 4.4 | Admin: classificazione AT (editor schema tabella1, test tool) | 1.5 | 4.1 |
| 4.5 | Admin: job monitor + audit log | 1 | 4.1 |

### Fase 5 — Integrazione AI e funzionalità avanzate (1 settimana)

| # | Task | Giorni | Dipendenze |
|---|------|--------|------------|
| 5.1 | **analysis-service**: estrazione da pt-scraper-bfs | 1 | Fase 1 |
| 5.2 | Integrazione analisi AI nella URL detail page | 0.5 | 5.1, 3.5 |
| 5.3 | Timeline view per snapshot CDX | 1 | 3.4 |
| 5.4 | Merge collezioni (live + CDX) | 1 | 2.2 |
| 5.5 | Stats view con grafici (Chart.js / ngx-charts) | 1 | 3.4 |
| 5.6 | Test end-to-end completo | 1 | tutti |

**Totale stimato: ~9 settimane** (~45 giorni lavorativi)

### Confronto con proposta v1

| Aspetto | v1 | v2 |
|---------|----|----|
| Servizi Docker (applicativi) | 7 | 13 |
| Frontend | 2 SPA separate + tab | 1 SPA unica |
| Indici ES | 7 indici eterogenei | 3 indici normalizzati + 1 config |
| Admin UI | Nessuna | Completa (6 sottopagine) |
| Modello dati | nav docs + wayback-files | URL Collection / URL Entry uniforme |
| Effort | ~5 settimane | ~9 settimane |
| Manutenibilità | Media | Alta — ogni servizio è testabile in isolamento |
| Scalabilità | Limitata (monoliti pt-scraper-bfs) | Alta — ogni servizio scalabile indipendentemente |

---

## 12. Rischi e mitigazioni

| Rischio | Prob. | Impatto | Mitigazione |
|---------|:-----:|:-------:|-------------|
| **Complessità operativa** (13 container) | Alta | Medio | Docker Compose profiles per ambienti dev/staging/prod; health checks su ogni servizio; admin overview per monitoraggio |
| **Rate limiting Wayback Machine** (15 req/min) | Alta | Medio | Rate limiter thread-safe in cdx-service + metadata-service; cache risultati in ES; enrichment asincrono con job retry |
| **Latenza inter-servizi** (hop HTTP multipli) | Media | Basso | API Gateway con connection pooling; Redis cache per dati frequenti; batch operations per enrichment |
| **Mancanza copertura CDX** per alcune PA | Media | Medio | Fallback a crawl-service live; indicatore esplicito in UI; selezione fonte nel wizard |
| **Consistenza dati** fra indici ES | Media | Medio | collection-service come unico writer per url-collections e url-entries; saga pattern con compensazione; job idempotenti |
| **Effort di sviluppo** superiore alla v1 | Alta | Alto | Phased delivery: Fase 0-2 producono un MVP funzionante (discovery + listing); Fase 3-5 aggiungono UI completa e AI |
| **Comunicazione sincrona** (no message broker) | Bassa | Basso | Redis pub/sub per eventi asincroni (job progress); possibile evoluzione a RabbitMQ/Kafka se necessario |
| **Sicurezza API Gateway** | Media | Alto | Rate limiting globale su Nginx; autenticazione admin via JWT; CORS restrittivo; non esporre ES/Postgres in produzione |

---

## Riepilogo decisionale

| Domanda | Risposta | Motivazione |
|---------|----------|-------------|
| **Quanti frontend?** | Uno solo (Angular SPA) | SPA unica = esperienza utente coerente, nessun context switch, deploy semplificato |
| **Modello dati?** | URL Collection + URL Entry | Ogni cosa è un URL con metadati stratificati — nessuna astrazione "documento" o "file" separata dal concetto di URL |
| **Orchestrazione?** | collection-service come saga orchestrator | Un punto centrale che coordina discover/enrich/classify evita accoppiamento diretto tra servizi |
| **Admin integrata o separata?** | Integrata nella stessa SPA (route `/admin`) | Stesso deploy, stessa build, guard per autorizzazione; nessun frontend aggiuntivo |
| **Database condiviso?** | Un ES condiviso ma indici separati per servizio | Ogni servizio scrive solo nei propri indici; search-service ha accesso read-only cross-indice |
| **API Gateway?** | Nginx reverse proxy | Leggero, configurazione dichiarativa, sufficiente per il numero di servizi; upgradate a Traefik/Kong se serve service discovery |
| **Metadati utente dove?** | Dentro url_entry.user_metadata in ES | Nessun join cross-database; l'URL entry è la singola sorgente di verità per tutto ciò che riguarda quell'URL |
| **Memoria Docker** | ~14 GB (ES 1GB + Ollama 2GB + crawl4ai 1.5GB + 13 servizi ~0.5GB cad.) | Profili Docker per disabilitare ollama/crawl4ai in dev se non necessari |
