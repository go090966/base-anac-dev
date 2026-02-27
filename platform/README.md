# ANAC Transparency Platform

Piattaforma a microservizi per la gestione, analisi e monitoraggio delle sezioni di **Amministrazione Trasparente** (d.lgs. 33/2013) delle Pubbliche Amministrazioni italiane.

## Architettura

```
┌─────────────────────────────────────────────────────────────┐
│                    Angular 17 SPA (:4200)                   │
│  Dashboard │ Collezioni │ Ricerca │ IPA │ Analisi │ Chat AI │
└──────────────────────────┬──────────────────────────────────┘
                           │
                    ┌──────┴──────┐
                    │ Nginx GW    │
                    │  (:80)      │
                    └──────┬──────┘
       ┌───────┬───────┬───┴───┬───────┬───────┬───────┐
       │       │       │       │       │       │       │
  ipa-svc  cdx-svc  meta-svc coll-svc admin  tree   search
  :8001    :8003    :8004    :8005    :8006   :8009  :8010
       │       │       │       │       │       │       │
       └───────┴───────┴───┬───┴───────┴───────┘       │
                           │                            │
              ┌────────────┼────────────┐               │
              │            │            │               │
         PostgreSQL   Elasticsearch   Redis             │
          :5432         :9200        :6379              │
                           │                            │
              ┌────────────┤                            │
              │            │                            │
         analysis    rag-service ← llm-gateway          │
          :8011        :8007        :8008               │
                                     │                  │
                                   Ollama        crawl-service
                                   :11434          :8002
```

## Servizi

| Servizio | Porta | Tecnologia | Descrizione |
|----------|-------|------------|-------------|
| **spa-frontend** | 4200 | Angular 17 + Material | Single Page Application |
| **api-gateway** | 80 | Nginx | Reverse proxy / API gateway |
| **ipa-service** | 8001 | Python/FastAPI | Ricerca PA nel catalogo IPA (CKAN) |
| **crawl-service** | 8002 | Python/FastAPI | Crawler BFS per siti web |
| **cdx-service** | 8003 | Python/FastAPI | Query Wayback Machine CDX API |
| **metadata-service** | 8004 | Python/FastAPI | Enrichment HTTP + parsing file |
| **collection-service** | 8005 | Python/FastAPI | Orchestrazione CRUD collezioni |
| **admin-service** | 8006 | Python/FastAPI | Amministrazione, Tabella 1, audit |
| **rag-service** | 8007 | Python/FastAPI | Chat RAG con retrieval da ES |
| **llm-gateway** | 8008 | Python/FastAPI | Gateway LLM (Ollama + Groq) |
| **tree-service** | 8009 | Python/FastAPI | Classificazione AT + albero |
| **search-service** | 8010 | Java/Spring Boot | Ricerca full-text su Elasticsearch |
| **analysis-service** | 8011 | Python/FastAPI | Compliance, bilancio, schema eval |

## Infrastruttura

| Componente | Porta | Note |
|-----------|-------|------|
| **Elasticsearch** | 9200 | Indici: `url-collections`, `url-entries`, `admin-config` |
| **PostgreSQL** | 5432 | Tabelle: `audit_log`, `jobs` |
| **Redis** | 6379 | Cache IPA, session data |
| **Ollama** | 11434 | LLM locale (profilo `ai`) |
| **crawl4ai** | 11235 | Headless browser crawler (profilo `crawl`) |

## Quick Start

### Prerequisiti
- Docker + Docker Compose
- (Opzionale) Node.js 18+ per sviluppo locale del frontend

### Avvio completo

```bash
cd platform

# Solo servizi core (senza AI e crawling)
docker-compose up -d

# Con AI (Ollama + LLM Gateway + RAG)
docker-compose --profile ai up -d

# Con crawling live
docker-compose --profile crawl up -d

# Tutto
docker-compose --profile ai --profile crawl up -d
```

### Sviluppo frontend locale

```bash
cd platform/spa-frontend
npm install
npm start
# → http://localhost:4200 (proxy verso API gateway)
```

### Inizializzazione database

Al primo avvio, i seguenti script vengono eseguiti automaticamente:
- `scripts/init-db.sql` — Crea tabelle PostgreSQL
- `scripts/init-es.py` — Crea indici Elasticsearch con mapping

## Modello Dati

### Collezione (`url-collections`)
```json
{
  "id": "uuid",
  "name": "Comune di Roma - AT 2024",
  "root_url": "https://www.comune.roma.it/amministrazione-trasparente/",
  "source": "cdx|live",
  "status": "created|discovering|enriching|classifying|ready|error",
  "pa_code": "c_h501",
  "config": { "file_types": ["pdf"], "scan_mode": "path", "url_limit": 500 },
  "stats": { "total_urls": 0, "total_files": 0, "total_size_bytes": 0 },
  "tags": []
}
```

### URL Entry (`url-entries`)
Ogni URL ha 5 livelli di metadati:
1. **CDX Metadata** — Da Wayback Machine (timestamp, digest, status)
2. **HTTP Metadata** — Da HEAD request (content_type, size, server, headers)
3. **File Metadata** — Da download + parsing (pages, text, tables)
4. **Structure Metadata** — Da classificazione AT (sezione L1/L2, path_depth, parent)
5. **User Metadata** — Annotazioni manuali (notes, tags, custom_fields)

## Flusso Operativo

1. **Ricerca PA** → IPA Service cerca l'ente e rileva l'URL AT
2. **Crea Collezione** → Collection Service crea la collezione
3. **Discovery** → CDX o Crawl Service trovano le URL
4. **Enrichment** → Metadata Service arricchisce con metadati HTTP + file
5. **Classificazione** → Tree Service mappa le URL alle sezioni della Tabella 1
6. **Analisi** → Analysis Service verifica compliance, bilancio, qualità
7. **Chat AI** → RAG Service permette interrogazione in linguaggio naturale

## Struttura Directory

```
platform/
├── docker-compose.yml
├── api-gateway/
│   └── nginx.conf
├── scripts/
│   ├── init-db.sql
│   └── init-es.py
├── ipa-service/
├── cdx-service/
├── metadata-service/
├── collection-service/
├── admin-service/
├── tree-service/
├── crawl-service/
├── search-service/          (Java/Spring Boot)
├── analysis-service/
├── llm-gateway/
├── rag-service/
└── spa-frontend/            (Angular 17)
    └── src/
        └── app/
            ├── core/        (models, services, interceptors)
            ├── shared/      (header, sidebar, loading, tree-viewer...)
            └── features/    (dashboard, collections, search, ipa, analysis, chat, admin)
```

## API Endpoints Principali

| Endpoint | Servizio | Descrizione |
|----------|----------|-------------|
| `GET /api/ipa/search?q=` | ipa-service | Ricerca ente PA |
| `GET /api/ipa/transparency/{code}` | ipa-service | URL AT dell'ente |
| `GET /api/cdx/query?url=&from=&to=` | cdx-service | Query CDX |
| `POST /api/collections` | collection-service | Crea collezione |
| `GET /api/collections/{id}` | collection-service | Dettaglio collezione |
| `POST /api/collections/{id}/discover` | collection-service | Avvia discovery |
| `POST /api/collections/{id}/enrich` | collection-service | Avvia enrichment |
| `POST /api/collections/{id}/classify` | collection-service | Classifica AT |
| `POST /api/search/entries` | search-service | Ricerca full-text |
| `GET /api/search/suggest?q=` | search-service | Suggerimenti |
| `POST /api/analysis/compliance` | analysis-service | Check compliance |
| `POST /api/analysis/bilancio` | analysis-service | Analisi bilancio |
| `POST /api/rag/chat` | rag-service | Chat RAG |
| `GET /api/admin/health` | admin-service | Stato servizi |
| `GET /api/admin/tabella1` | admin-service | Sezioni Tabella 1 |
