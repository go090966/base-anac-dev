# Troubleshooting

## 1) Sintomo: “Non presente nei documenti forniti.” anche se il documento è indicizzato

### Contesto e sintomi
- Scenario tipico: crei una sessione RAG con un PDF valido, ma in chat ottieni:
  - `event: sources` vuoto (oppure irrilevante) e risposta “Non presente nei documenti forniti.”
- La percezione lato utente è che il “file” non venga visto/visualizzato dalla RAG.

### Root cause (analisi tecnica)
- **Embeddings disabilitati o non configurati**: la retrieval ricade sul solo matching lessicale (BM25).
  - Query generiche (“riassumi questo documento”, “cosa contiene”) non contengono termini distintivi presenti nei chunk → score basso.
- **Gating “low evidence”**: se la retrieval non raggiunge una soglia minima, la generazione viene bloccata per evitare allucinazioni.

Riferimenti codice:
- Retrieval + low-evidence gating: [rag-service/server.py](rag-service/server.py)

### Soluzione implementata
- **Embeddings abilitati** tramite provider OpenAI-compatible locale (Ollama), così la retrieval torna semantica.
  - Stack: servizio `ollama` in [docker-compose.yml](../docker-compose.yml).
  - Config: `.llm.env` / `.llm.env.example`.
- **Fallback per query generiche**: per domande “riassuntive” (es. “riassumi questo documento”), se la retrieval lessicale fallisce, il servizio usa i primi chunk della sessione come contesto invece di rispondere subito “Non presente”.

### Testing (come verificarlo)
1. Verifica che la sessione venga creata:
   - `POST /v1/rag/sessions` deve tornare `sources>0` e `chunks>0`.
2. Verifica che la chat produca fonti:
   - `POST /v1/rag/chat/{session_id}/stream` deve emettere `event: sources` con elementi.
3. Se usi embeddings con Ollama:
   - il modello embeddings deve essere disponibile:
     - `docker compose exec ollama ollama list`

---

## 2) Sintomo: Groq 403 “Access denied. Please check your network settings.”

### Contesto e sintomi
- Le chiamate a `https://api.groq.com/openai/v1/*` ritornano 403 dal container o dall’host.
- In chat RAG compare un errore durante la generazione, anche se le fonti vengono recuperate correttamente.

### Root cause
- Blocco lato rete/Cloudflare: spesso VPN o reti aziendali filtrate.

### Soluzione
- Disabilitare VPN o usare rete non filtrata.
- Se necessario, configurare `HTTP_PROXY/HTTPS_PROXY/NO_PROXY` in `.env` (propagate ai container).

---

## 3) Sintomo: Elasticsearch in rosso / timeout durante indicizzazione

### Contesto e sintomi
- `POST /v1/rag/sessions` può fallire con `Elasticsearch error: Connection timed out`.
- `_cluster/health` torna `red`.

### Root cause
- Watermark disco: con spazio libero ridotto Elasticsearch può limitare allocazione/operazioni.

### Soluzione
- Per ambiente locale, disabilitare la disk-threshold allocation in Elasticsearch:
  ```bash
  curl -X PUT http://localhost:9200/_cluster/settings -H 'Content-Type: application/json' -d '{"persistent":{"cluster.routing.allocation.disk.threshold_enabled":false}}'
  ```

---

## 4) Sintomo: non appare l’icona refresh (⟳) accanto al TreeView

### Contesto e sintomi
- La UI si apre correttamente e il treeview funziona, ma non compare il bottone di refresh “Aggiorna struttura con crawl on demand”.

### Root cause
- La UI è servita dal container `pt-scraper-bfs` (static files inclusi nell’immagine). Se non ricostruisci/recrei il container dopo una modifica a `pt-scraper-bfs/web/index.html`, il browser continua a ricevere la versione precedente dell’HTML.

### Soluzione
1. Ricostruire e ricreare il servizio:
   - `docker compose up -d --build pt-scraper-bfs`
2. Hard reload del browser (Cmd/Ctrl+Shift+R) per bypassare la cache del browser.

### Verifica
- Apri `http://localhost:18081/` e controlla che nell’HTML sia presente `id="tree-refresh-btn"`.
