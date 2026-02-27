# PT Transparency App

Applicazione per l'esplorazione e l'analisi dell'**Amministrazione Trasparente** (d.lgs. 33/2013) delle Pubbliche Amministrazioni.

## Funzionalità

- **TreeView AT**: struttura gerarchica riorganizzata secondo l'Allegato 1 del d.lgs. 33
- **Crawl on-demand**: indicizzazione e refresh della struttura da siti PA
- **Analisi Bilancio**: estrazione dati da PDF con parser deterministico a 3 livelli + LLM (Groq)
- **RAG multi-PDF**: sintesi semantica di documenti selezionati con streaming SSE
- **Pubblicazione**: classificazione documenti secondo schemi DLGS 33
- **LLM Gateway**: routing intelligente Groq (cloud) / Ollama (locale) con fallback automatico

## Requisiti

- Docker Engine / Docker Desktop
- Docker Compose v2
- 8 GB RAM, 10+ GB disco
- **GROQ_API_KEY** (per analisi AI, RAG, bilanci)

## Avvio rapido

```bash
# 1. Entra nel repo
cd pt-transparency-app

# 2. Configura ambiente
cp .env.example .env
cp .llm.env.example .llm.env
# → Modifica .llm.env e inserisci GROQ_API_KEY=xxx

# 3. Avvia (8 servizi Docker)
docker compose up -d --build

# 4. Apri UI
open http://localhost:18081
```

> **Nota**: la prima volta Ollama scaricherà il modello di embeddings (`nomic-embed-text`, ~274MB). L'avvio completo può richiedere 5-10 minuti.

## Servizi e Porte

| Servizio | Porta host | Porta interna | Descrizione |
|----------|------------|---------------|-------------|
| `pt-scraper-bfs` | **18081** | 8080 | Backend principale + UI web (FastAPI) |
| `tree-service` | 8002 | 8002 | Crawl BFS, struttura AT, indicizzazione |
| `rag-service` | 18090 | 8090 | RAG chat streaming SSE, embeddings |
| `llm-gateway` | — | 8088 | Router LLM (Groq → Ollama fallback) |
| `elasticsearch` | 9200 | 9200 | Indici full-text + vector search |
| `crawl4ai` | 11235 | 11235 | Web crawler headless |
| `redis` | — | 6379 | Cache, code crawl, job queue |
| `ollama` | — | 11434 | Embeddings locali (nomic-embed-text) |

> Le porte host sono configurabili via `.env` (es. `BFS_PORT`, `ES_PORT`, `RAG_PORT`).  
> I servizi interni (llm-gateway, redis, ollama) non espongono porte sull'host per sicurezza.

## Struttura

```
pt-transparency-app/
├── pt-scraper-bfs/     # Backend + UI (FastAPI, HTML/JS)
│   └── schemi di pubblicazione/  # Schemi AT ANAC
├── tree-service/       # Crawl + indicizzazione Elasticsearch
├── llm-gateway/        # Router LLM (Groq/Ollama)
├── rag-service/        # RAG chat, embeddings, sessioni
├── config/             # Configurazione crawl4ai
├── data/               # Dati crawled (volume)
├── docs/               # Documentazione tecnica
├── docker-compose.yml  # Stack completo (8 servizi)
├── .env.example        # Template variabili ambiente
└── .llm.env.example    # Template chiavi API LLM
```

## Rete Docker

Questo stack crea una rete `pt-transparency_backend` a cui si connette anche `document-manager-ms` (dal docker-compose.yml radice del workspace). Questo consente al backend Java di accedere a Elasticsearch e pt-scraper-bfs. **Avviare sempre questo stack prima di Document Manager.**

## Documentazione

- [ARCHITETTURA.md](docs/ARCHITETTURA.md) — Architettura, pipeline bilancio a 3 livelli, frontend
- [DEPLOYMENT.md](docs/DEPLOYMENT.md) — Guida deployment
- [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) — Risoluzione problemi noti
- [REQUISITI_AT_DLGS33.md](docs/REQUISITI_AT_DLGS33.md) — Requisiti legali d.lgs. 33/2013

## Variabili ambiente principali

| Variabile | Default | Descrizione |
|-----------|---------|-------------|
| `GROQ_API_KEY` | — | Chiave API Groq (**obbligatoria** per analisi AI) |
| `BFS_PORT` | 18081 | Porta host UI principale |
| `ES_PORT` | 9200 | Porta host Elasticsearch |
| `RAG_PORT` | 18090 | Porta host RAG service |
| `TREEVIEW_SCHEMA` | tabella1 | Schema riorganizzazione AT (d.lgs. 33) |
| `RAG_MAX_CHARS` | 40000 | Limite contesto RAG (evita errori 413) |
| `GROQ_MODEL` | llama-3.3-70b-versatile | Modello Groq per fallback |
| `EMBEDDINGS_MODEL` | nomic-embed-text | Modello Ollama per embeddings |

## Stop e reset

```bash
docker compose down          # Ferma i container (dati persistenti)
docker compose down -v       # Ferma e cancella tutti i dati (ES, Redis, Ollama)
```

## Licenza

Uso interno / valutazione.
