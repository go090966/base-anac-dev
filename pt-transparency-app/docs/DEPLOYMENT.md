# Guida Deployment

## Requisiti

| Risorsa | Minimo | Consigliato |
|---------|--------|-------------|
| Docker Engine / Docker Desktop | v20+ | ultima stabile |
| Docker Compose | v2 | v2.20+ |
| RAM | 8 GB | 12+ GB |
| Disco | 10 GB | 20+ GB (modelli Ollama + dati ES) |
| CPU | 4 core | 8+ core |

### Stima risorse per servizio

| Servizio | RAM | Disco | Note |
|----------|-----|-------|------|
| Elasticsearch | 1-2 GB | variabile | `ES_JAVA_OPTS` configurabile |
| Ollama | 1-2 GB | ~300 MB per modello | `nomic-embed-text` scaricato automaticamente |
| crawl4ai | 1 GB | `shm_size: 1gb` | Browser headless |
| pt-scraper-bfs | 256 MB | — | FastAPI leggero |
| tree-service | 128 MB | — | Python |
| rag-service | 256 MB | — | Python |
| llm-gateway | 128 MB | — | Python |
| Redis | 64 MB | — | Cache |

## Configurazione

1. Copia i template:
   ```bash
   cp .env.example .env
   cp .llm.env.example .llm.env
   ```

2. Modifica `.llm.env` e inserisci `GROQ_API_KEY=xxx` (**obbligatorio** per analisi AI, RAG, bilanci)

3. Opzionale: modifica `.env` per porte, limiti, bind address. Variabili principali:
   ```bash
   BFS_PORT=18081           # Porta UI
   ES_PORT=9200             # Porta Elasticsearch
   RAG_PORT=18090           # Porta RAG service
   ES_BIND_ADDR=127.0.0.1   # Bind address (127.0.0.1 = solo locale)
   GROQ_MODEL=llama-3.3-70b-versatile  # Modello LLM
   ```

## Avvio

```bash
docker compose up -d --build
```

### Primo avvio — Modello embeddings Ollama

Al primo avvio, Ollama scarica automaticamente il modello `nomic-embed-text` (~274 MB).
Verificare che il download sia completato:

```bash
docker compose exec ollama ollama list
# Deve mostrare: nomic-embed-text:latest
```

Se il modello non è presente, scaricarlo manualmente:
```bash
docker compose exec ollama ollama pull nomic-embed-text
```

## Verifica

```bash
# UI principale
curl -sI http://localhost:18081 | head -1     # HTTP/1.1 200 OK

# Servizi
curl -s http://localhost:8002/health           # tree-service
curl -s http://localhost:18090/health          # rag-service

# Elasticsearch
curl -s http://localhost:9200/_cluster/health  # status: green/yellow
```

## Stop

```bash
docker compose down
```

## Reset dati

```bash
docker compose down -v   # Cancella tutti i volumi: dati ES, Redis, modelli Ollama
```

## Ricostruzione singolo servizio

```bash
docker compose up -d --build pt-scraper-bfs
docker compose up -d --build rag-service
```

## Produzione

Per un deployment in produzione, considerare:

1. **Sicurezza Elasticsearch**: abilitare `xpack.security.enabled=true` e configurare credenziali
2. **Bind address**: cambiare `ES_BIND_ADDR=0.0.0.0` solo se necessario esporre ES all'esterno
3. **HTTPS**: inserire un reverse proxy (nginx/traefik) davanti ai servizi esposti
4. **Backup**: configurare snapshot ES e backup volumi Redis
5. **Risorse**: aumentare `ES_JAVA_OPTS` e limiti memoria Docker per carichi elevati
6. **Monitoraggio**: i servizi espongono `/health`; configurare alerting su failure
7. **Rate limiting Groq**: rispettare i limiti API Groq (configurare `GROQ_TIMEOUT_SEC` e `BILANCIO_GROQ_413_RETRIES`)
