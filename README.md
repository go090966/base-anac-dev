# Piattaforma Trasparenza PA — ANAC (Branch Dev)

Piattaforma per l'esplorazione, l'analisi e la gestione della **trasparenza pubblica** delle PA italiane, conforme al d.lgs. 33/2013.

> **Branch di sviluppo** — include il modulo **Monitoraggio Mediatico** (`gdelt-news-analyzer`) non presente nel branch principale. Usa `docker-compose-dev.yml` per avviare l'ambiente di sviluppo.

## Panoramica del Workspace

Il workspace contiene **4 sotto-progetti** interconnessi:

| Sotto-progetto | Descrizione | Stato |
|----------------|-------------|-------|
| **Document Manager** (`document-manager-ms/` + `document-manager-mf/`) | CRUD documenti con microfrontend Angular e backend Spring Boot | ✅ Produzione |
| **PT Transparency App** (`pt-transparency-app/`) | Crawl, analisi bilancio, RAG, struttura AT delle PA | ✅ Produzione |
| **Monitoraggio Mediatico** (`gdelt-news-analyzer/`) | Analisi rassegna stampa, sentiment 2 fasi, DeepSearch AI su qualsiasi PA | ✅ Dev |
| **Platform v2** (`platform/`) | Architettura target a 13 microservizi (da PROPOSTA_INTEGRAZIONE.md) | 🚧 In sviluppo |

### Relazione tra i sotto-progetti

```
┌──────────────────────────────────────────────────────────────────────────────┐
│  Document Manager (docker-compose.yml radice)                               │
│                                                                              │
│  ┌──────────────────────┐    ┌──────────────────────┐    ┌──────────────┐   │
│  │  Angular Frontend    │    │  Java Backend         │    │ PostgreSQL   │   │
│  │  (document-manager-  │◄──►│  (document-manager-  │◄──►│ 15 + ES 8.17│   │
│  │   mf) :4216          │    │   ms) :8081           │    │ :5433/:29200 │   │
│  └──────────────────────┘    └─────────┬────────────┘    └──────────────┘   │
│                                        │                                     │
│                          rete esterna: pt-transparency_backend               │
│                                        │                                     │
├────────────────────────────────────────┼─────────────────────────────────────┤
│  PT Transparency App (pt-transparency-app/docker-compose.yml)               │
│                                        │                                     │
│  ┌─────────────┐  ┌───────────┐  ┌────▼────────┐  ┌──────────┐             │
│  │ tree-service │  │rag-service│  │pt-scraper-  │  │llm-      │             │
│  │ :8002        │  │:8090      │  │bfs :18081   │  │gateway   │             │
│  └──────┬──────┘  └─────┬─────┘  └─────────────┘  └────┬─────┘             │
│         │               │                               │                    │
│  ┌──────▼──────┐  ┌─────▼─────┐  ┌──────────┐   ┌─────▼─────┐             │
│  │Elasticsearch│  │  Ollama   │  │  Redis    │   │ Groq API  │             │
│  │:9200        │  │           │  │           │   │ (esterno) │             │
│  └─────────────┘  └───────────┘  └──────────┘   └───────────┘             │
└──────────────────────────────────────────────────────────────────────────────┘
```

> **Dipendenza cross-stack**: `document-manager-ms` si collega alla rete Docker di `pt-transparency-app` (rete esterna `pt-transparency_backend`) per accedere a Elasticsearch e all'endpoint `pt-scraper-bfs`. Avviare prima `pt-transparency-app`.

---

## Requisiti

- Docker Engine / Docker Desktop
- Docker Compose v2
- 8 GB RAM, 10+ GB disco
- Java 11+ / Maven 3.6+ (solo sviluppo locale backend)
- Node.js 14+ / npm 6+ (solo sviluppo locale frontend)
- **GROQ_API_KEY** (per analisi AI, RAG, bilanci)

## Avvio rapido

```bash
# 1. Avvia PT Transparency App (crea la rete Docker condivisa)
cd pt-transparency-app
cp .env.example .env && cp .llm.env.example .llm.env
# → Modifica .llm.env con GROQ_API_KEY=xxx
docker compose up -d --build

# 2. Avvia Document Manager (dalla radice del workspace)
cd ..
docker compose up -d --build

# 3. Accedi alle UI
# Frontend Document Manager: http://localhost:4216
# UI PT Transparency:        http://localhost:18081
# API Backend:               http://localhost:8081
# Swagger UI:                http://localhost:8081/swagger-ui.html
```

## Struttura del Workspace

```
Base-anac-dev/
├── docker-compose-dev.yml          # Stack completo versione dev (include gdelt-news-analyzer)
├── docker-compose.yml              # Stack Document Manager produzione (4 servizi)
├── README.md                       # ← Questo file
├── MONITORAGGIO_MEDIATICO.md       # Documentazione tecnica Monitoraggio Mediatico
├── PROPOSTA_INTEGRAZIONE.md        # Proposta architettura v2 (platform/)
│
├── document-manager-ms/            # Backend Java Spring Boot
│   ├── src/main/java/it/anticorruzione/dev/documentmanager/
│   │   ├── controller/             # REST API Controllers
│   │   │   ├── DocumentoController         → /api/v1/documenti
│   │   │   ├── ElasticsearchController     → /api/v1/elasticsearch
│   │   │   ├── ElasticsearchRepositoryController → /api/elasticsearch/repositories
│   │   │   ├── ExternalDocumentController  → /api/v1/external-documents
│   │   │   └── TransparencyProxyController → /api/v1/transparency
│   │   ├── service/                # Business Logic
│   │   ├── repository/             # JPA Repositories
│   │   ├── model/                  # Entity Classes
│   │   ├── dto/                    # Data Transfer Objects
│   │   ├── mapper/                 # MapStruct Mappers
│   │   └── exception/              # Global Exception Handler
│   ├── pom.xml
│   └── Dockerfile
│
├── document-manager-mf/            # Frontend Angular 12 Microfrontend
│   ├── src/app/
│   │   ├── components/
│   │   │   ├── documento-list/     # Lista documenti
│   │   │   ├── documento-form/     # Form creazione/modifica
│   │   │   ├── documento-detail/   # Dettaglio documento
│   │   │   ├── transparency-search/# Ricerca PA + Analisi Bilancio + RAG
│   │   │   └── analysis/           # Analisi documenti
│   │   └── services/
│   ├── package.json
│   └── Dockerfile
│
├── gdelt-news-analyzer/            # Microservizio Monitoraggio Mediatico (FastAPI :9003)
│   ├── app/
│   │   ├── routes/news.py          # Endpoint /articles /rss-scan /sentiment /predict
│   │   ├── services/
│   │   │   ├── trafilatura_client.py # 25+ feed RSS + filtro rilevanza 3 livelli
│   │   │   ├── google_news_client.py # Scraping Google News RSS per PA
│   │   │   ├── groq_sentiment.py     # Analisi AI con llama-3.3-70b
│   │   │   └── redis_cache.py        # Cache TTL differenziata per endpoint
│   │   └── config.py               # Keyword categories, parametri, path
│   ├── main.py                     # Entrypoint FastAPI
│   └── Dockerfile
│
├── pt-transparency-app/            # App Trasparenza PA (8 servizi Docker)
│   ├── pt-scraper-bfs/             # Backend + UI (FastAPI)
│   ├── tree-service/               # Crawl + struttura AT
│   ├── rag-service/                # RAG chat + embeddings
│   ├── llm-gateway/                # Router LLM (Groq/Ollama)
│   ├── docs/                       # Documentazione tecnica
│   └── docker-compose.yml
│
├── platform/                       # Architettura target v2 (13 microservizi)
│   ├── spa-frontend/               # Angular 17 SPA
│   ├── api-gateway/                # Nginx routing
│   ├── ipa-service/                # Registro PA
│   ├── tree-service/               # Crawl
│   └── ...                         # Altri microservizi
│
└── doc/                            # Documentazione ANAC di riferimento
    ├── mf-main/                    # Guide microfrontend ANAC
    └── lib-main/                   # Librerie Java + UI Kit ANAC
```

---

## Document Manager — Dettaglio

### Stack tecnologico

| Componente | Tecnologia |
|------------|------------|
| **Backend** | Spring Boot 2.7, Spring Data JPA, MapStruct, Lombok, SpringDoc OpenAPI |
| **Database** | PostgreSQL 15 (produzione), Elasticsearch 8.17 (ricerca full-text) |
| **Frontend** | Angular 12, single-spa, Bootstrap Italia, RxJS |
| **UI Kit** | `@anacnpm/anac-lib-ui-kit`, `@anacnpm/anac-lib-auth`, `@anacnpm/anac-lib-language` |

### Servizi Docker (docker-compose.yml radice)

| Servizio | Immagine/Build | Porta host | Ruolo |
|----------|---------------|------------|-------|
| `document-manager-mf` | Build locale | **4217** (dev) / 4216 (prod) | Frontend Angular |
| `document-manager-ms` | Build locale | **8081** | Backend Spring Boot |
| `document-manager-db` | postgres:15-alpine | 5433 | Database PostgreSQL |
| `elasticsearch` | ES 8.17.0 | 29200 | Ricerca full-text (locale) |
| `gdelt-news-analyzer` | Build locale | **9003** | Monitoraggio Mediatico (solo dev) |
| `redis` | redis:alpine | — | Cache condivisa tra servizi (solo dev) |

### API Endpoints

| Metodo | Endpoint | Descrizione |
|--------|----------|-------------|
| GET | `/api/v1/documenti` | Lista tutti i documenti |
| GET | `/api/v1/documenti/{id}` | Dettaglio documento |
| POST | `/api/v1/documenti` | Crea nuovo documento |
| PUT | `/api/v1/documenti/{id}` | Aggiorna documento |
| DELETE | `/api/v1/documenti/{id}` | Elimina documento |
| GET | `/api/v1/documenti/stato/{stato}` | Filtra per stato |
| GET | `/api/v1/documenti/categoria/{categoria}` | Filtra per categoria |
| GET | `/api/v1/documenti/search?titolo={query}` | Ricerca per titolo |
| * | `/api/v1/transparency/**` | Proxy verso pt-scraper-bfs |
| * | `/api/v1/elasticsearch/**` | Operazioni Elasticsearch |
| * | `/api/v1/external-documents/**` | Documenti esterni |
| * | `/api/elasticsearch/repositories/**` | Gestione repository ES |

### Avvio locale (senza Docker)

```bash
# Backend
cd document-manager-ms
mvn clean install
mvn spring-boot:run
# → http://localhost:8081
# → Swagger: http://localhost:8081/swagger-ui.html

# Frontend
cd document-manager-mf
npm install
npm run start
# → http://localhost:4216
```

### Funzionalità Document Manager

- **CRUD Documenti**: creazione, lettura, aggiornamento, eliminazione con conferma
- **Filtri e Ricerca**: per titolo, categoria (Manuali, Guide, Specifiche, Contratti, Report), stato (Bozza, In Revisione, Pubblicato)
- **Ricerca PA**: esplorazione Amministrazione Trasparente delle PA italiane
- **Analisi Bilancio**: parsing deterministico + LLM di PDF bilancio PA
- **RAG Chat**: interrogazione semantica multi-documento
- **Proxy Trasparenza**: accesso diretto a tree-service e pt-scraper-bfs

### Campi Documento

| Campo | Tipo | Descrizione |
|-------|------|-------------|
| titolo | String | Titolo del documento |
| descrizione | String | Descrizione dettagliata |
| categoria | Enum | Categoria del documento |
| stato | Enum | Stato (BOZZA/IN_REVISIONE/PUBBLICATO) |
| autore | String | Autore del documento |
| versione | Integer | Numero versione (auto-incremento) |
| dataCreazione | DateTime | Data creazione (automatica) |
| dataModifica | DateTime | Data ultima modifica (automatica) |

---

## PT Transparency App — Dettaglio

Vedi [pt-transparency-app/README.md](pt-transparency-app/README.md) per la guida completa.

### Servizi Docker (pt-transparency-app/docker-compose.yml)

| Servizio | Porta host | Ruolo |
|----------|------------|-------|
| `pt-scraper-bfs` | **18081** | Backend principale + UI web |
| `tree-service` | 8002 | Crawl BFS, struttura AT, Elasticsearch |
| `rag-service` | 18090 | RAG chat streaming SSE, embeddings |
| `llm-gateway` | — | Router LLM (Groq con fallback Ollama) |
| `elasticsearch` | 9200 | Indici full-text + vector search |
| `redis` | — | Cache, code, job queue |
| `ollama` | — | Embeddings locali (nomic-embed-text) |
| `crawl4ai` | 11235 | Web crawler headless |

### Documentazione tecnica

- [ARCHITETTURA.md](pt-transparency-app/docs/ARCHITETTURA.md) — Architettura, pipeline bilancio, frontend
- [DEPLOYMENT.md](pt-transparency-app/docs/DEPLOYMENT.md) — Guida deployment
- [TROUBLESHOOTING.md](pt-transparency-app/docs/TROUBLESHOOTING.md) — Risoluzione problemi
- [REQUISITI_AT_DLGS33.md](pt-transparency-app/docs/REQUISITI_AT_DLGS33.md) — Requisiti d.lgs. 33/2013

---

## Platform v2 — Architettura Target

Vedi [platform/README.md](platform/README.md) e [PROPOSTA_INTEGRAZIONE.md](PROPOSTA_INTEGRAZIONE.md).

Architettura a 13 microservizi con Angular 17 SPA, API Gateway Nginx, e profili Docker (`default`, `ai`, `crawl`). In fase di sviluppo.

---

## Monitoraggio Mediatico (versione Dev)

Il modulo di Monitoraggio Mediatico è la funzionalità principale aggiunta in questo branch. Permette di analizzare in tempo reale la copertura giornalistica di qualsiasi PA italiana.

### Caratteristiche principali

- **25+ feed RSS italiani** (ANSA, Corriere, Repubblica, Il Fatto, Il Sole 24 Ore, ecc.) + Google News RSS dinamico per ogni PA
- **Filtro rilevanza a 3 livelli** — solo articoli effettivamente correlati alla PA ricercata
- **Sentiment a 2 fasi client-side** — risultato preliminare immediato poi affinato con i dati RSS
- **DeepSearch AI** — analisi contestuale con Groq LLM (llama-3.3-70b-versatile) sui titoli degli ultimi 40 articoli
- **Cache Redis** — scansioni non ripetute sulla stessa PA (TTL configurabile)

### Avvio (versione dev)

```bash
# Dalla radice del workspace
docker compose -f docker-compose-dev.yml up -d \
  document-manager-db redis document-manager-ms document-manager-mf gdelt-news-analyzer

# Frontend su porta 4217 (diversa dal branch prod che usa 4216)
open http://localhost:4217
```

### Variabili d'ambiente richieste

Creare un file `.env` nella radice con:

```env
GROQ_API_KEY=gsk_...         # obbligatorio per DeepSearch AI
NEWSDATA_API_KEY=...         # opzionale, fallback su Google News gratuito
```

> Per la documentazione tecnica completa (architettura, pipeline sentiment, filtro RSS, API endpoint) vedi **[MONITORAGGIO_MEDIATICO.md](MONITORAGGIO_MEDIATICO.md)**.

---

## Testing

```bash
# Backend Java
cd document-manager-ms && mvn test

# Frontend Angular
cd document-manager-mf && npm run test
```

## Note di Sviluppo

1. **CORS**: il backend è configurato con CORS abilitato per le chiamate dal frontend in sviluppo
2. **Database**: PostgreSQL 15 in produzione (Docker). Per sviluppo locale senza Docker, configurare `application.properties`
3. **Single-SPA**: il frontend è esportato come microfrontend sulla porta 4216
4. **Documentazione API**: disponibile su `/swagger-ui.html` con il backend in esecuzione
5. **Ordine di avvio**: avviare sempre `pt-transparency-app` prima di `document-manager` (rete Docker condivisa)

## Riferimenti

- `doc/mf-main/` — Guida architettura microfrontend ANAC
- `doc/lib-main/` — Librerie Java e componenti UI Kit ANAC