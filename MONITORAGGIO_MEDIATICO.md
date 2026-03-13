# Monitoraggio Mediatico — Documentazione Tecnica

## Panoramica

Il **Monitoraggio Mediatico** è il modulo più avanzato della piattaforma Base-ANAC Dev. Permette di analizzare in tempo reale la copertura giornalistica di qualsiasi Pubblica Amministrazione italiana rispetto ai temi di corruzione, appalti e irregolarità.

Il modulo è composto da due parti principali:
- **Frontend Angular** (`document-manager-mf`) — componente `GdeltNewsMonitoringComponent`
- **Backend FastAPI** (`gdelt-news-analyzer`) — microservizio su porta 9003

---

## Architettura Generale

```
┌─────────────────────────────────────────────────────────────────┐
│  Browser (Angular 12 — porta 4217)                              │
│                                                                  │
│  GdeltNewsMonitoringComponent                                    │
│    ├── Tab Sentiment   (calcolo client-side + Chart.js)         │
│    ├── Tab Articoli    (Google News + RSS unificati)             │
│    └── Tab Estrazione  (scansione RSS parametrizzata)            │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP (nginx proxy /api/news/)
┌──────────────────────────▼──────────────────────────────────────┐
│  gdelt-news-analyzer (FastAPI — porta 9003 interna)             │
│                                                                  │
│  GET /api/news/articles      ← Google News + NewsData.io        │
│  GET /api/news/rss-scan      ← feedparser su 25+ feed RSS       │
│  GET /api/news/sentiment     ← Groq LLM (llama-3.3-70b)        │
│  GET /api/news/predict       ← modello ML locale                │
│  GET /api/news/ai-analysis   ← Groq DeepSearch                  │
│                                                                  │
│  Redis (cache TTL configurabile)                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## Selezione della PA

L'utente cerca la PA tramite una barra di ricerca con autocomplete. La ricerca è gestita con un `Subject` RxJS con `debounceTime(300ms)` e `distinctUntilChanged()` per evitare chiamate ridondanti all'API di trasparenza.

Una volta selezionata la PA, il `AdministrationStateService` emette il valore e il componente reagisce tramite subscription, avviando automaticamente `loadAllData()`.

---

## Tab Sentiment — Analisi del Tono Mediatico

### Filosofia del calcolo

Il sentiment **non** è calcolato sul backend tramite una singola chiamata API: è computato interamente **lato client** in TypeScript attraverso una pipeline a due fasi che permette di mostrare un risultato preliminare immediato e poi affinarlo progressivamente con i dati RSS.

### Fase 1 — Risultato Preliminare (da Google News)

Non appena gli articoli Google News sono caricati, il metodo `_onArticlesReadyForSentiment()` calcola subito un primo indice del sentiment basandosi sul campo `tone` già presente in ogni articolo (valorizzato dal backend tramite GDELT/NewsData.io).

```
sentimentPhase = 'preliminary'   ← banner giallo "⚡ Indicatore preliminare"
```

La distribuzione categorica viene calcolata con soglie fisse:

| Valore `tone` | Categoria        |
|---------------|------------------|
| < -3          | Molto Negativo   |
| -3 ... -1     | Negativo         |
| -1 ... +1     | Neutro           |
| +1 ... +3     | Positivo         |
| > +3          | Molto Positivo   |

### Fase 2 — Affinamento con RSS

In parallelo al caricamento degli articoli, `loadAllData()` avvia silenziosamente anche la scansione RSS (`_rssPreloading = true`). Quando entrambe le sorgenti sono pronte, `_refineWithRss()` ricalcola il sentiment includendo anche gli articoli RSS.

```
sentimentPhase = 'refining'   ← banner blu "🔄 Affinamento in corso..."
sentimentPhase = 'complete'   ← banner verde "✅ Analisi completa"
```

Per gli articoli RSS il tono non è disponibile direttamente, quindi viene **stimato** in base alle keyword trovate:

```typescript
// Keyword molto negative → -2 ciascuna
const veryNeg = new Set(['corruzione', 'tangente', 'antimafia', 'riciclaggio',
  'peculato', 'concussione', 'collusione', 'racket', 'pizzo', 'turbativa']);

// Altre keyword di dominio → -1 ciascuna
// Nessuna keyword trovata → -0.5 (tono leggermente negativo di default)
// Floor: -5 (non oltre)
```

### Tono medio e keyword

Il `avg_tone` finale è la media aritmetica dei toni di tutti gli articoli (Google News con tono reale + RSS con tono stimato). Le keyword sono aggregate in una mappa di frequenze e ordinate per occorrenza (top 12). Il `coverage_trend` viene determinato dalla percentuale di articoli pubblicati negli ultimi 7 giorni sul totale:

- > 40% nell'ultima settimana → `📈 In aumento`
- > 20% nell'ultima settimana → `📊 Stabile`
- altrimenti → `📉 In calo`

### Barometro visivo

Il grafico donut (Chart.js) viene ridisegnato a ogni cambio di fase. I colori seguono una scala semantica:

| Categoria        | Colore           |
|------------------|------------------|
| Molto Negativo   | `#B71C1C` rosso scuro |
| Negativo         | `#F44336` rosso  |
| Neutro           | `#FFC107` ambra  |
| Positivo         | `#4CAF50` verde  |
| Molto Positivo   | `#2E7D32` verde scuro |

### DeepSearch Mediatica (Groq AI)

Tramite il bottone "Avvia DeepSearch Mediatica" viene chiamato il backend che interroga **Groq** con il modello `llama-3.3-70b-versatile`. Il prompt include i titoli degli ultimi 40 articoli e restituisce:

- 10 punti di analisi strutturata
- Verdetto del sentiment (`positivo` / `misto` / `neutro` / `critico`)
- Livello di rischio (`basso` / `medio` / `alto` / `critico`)

Il bottone è disabilitato durante il caricamento degli articoli e si abilita automaticamente quando i dati sono disponibili.

---

## Tab Articoli — Feed Unificato

### Struttura

Gli articoli sono presentati in un feed unico che mescola due sorgenti:

1. **Google News** — recuperati tramite `GoogleNewsClient` sul backend (scraping RSS di Google News con query contestualizzata `"[nome PA]" appalti OR corruzione OR inchiesta`)
2. **RSS** — articoli già caricati dalla scansione, mostrati con lo stesso layout degli articoli Google News

Entrambi i tipi usano **esattamente la stessa struttura HTML** con classe `article-card`, differenziati da un badge sorgente:
- `source-google` → `🔵 Google News`
- `source-rss` → `📡 RSS`

### Paginazione

Gli articoli Google News sono paginati (20 per pagina). Il bottone "Carica altri" fa una nuova chiamata con `page++` e accumula i risultati nella lista esistente senza ricaricare la pagina.

### Lampadina AI (Sintesi Documento)

Ogni articolo ha un bottone lampadina (`💡`) che apre una modale con la sintesi generata da Groq del documento all'URL indicato. La chiamata va direttamente all'endpoint `/api/news/ai-analysis-url`.

---

## Tab Estrazione RSS — Scansione Feed

### Fonti monitorate

Il sistema scansiona in parallelo **25+ feed RSS italiani** più feed Reddit via JSON API:

| Categoria         | Fonti                                                        |
|-------------------|--------------------------------------------------------------|
| PA / Anticorruzione | Agenda Digitale PA, Forum PA, Diritto.it, LeggiOggi, Openpolis |
| Economiche        | Il Sole 24 Ore (3 sezioni)                                   |
| ANSA              | Cronaca, Politica, Economia                                  |
| Generaliste       | Corriere della Sera, La Repubblica, Il Fatto Quotidiano, ANSA e altri 10+ |
| Social            | Reddit (r/italy, r/politicaitaliana, r/italiadollaro)        |
| Dinamica          | Google News RSS (query contestualizzata per PA)              |

### Filtro di rilevanza (cascata AND)

Ogni articolo RSS viene sottoposto a un filtro a 3 livelli (tutti richiedono presenza PA):

| Livello | Condizione di inclusione |
|---------|--------------------------|
| L1 | Nome PA esatto nel testo (title + summary) |
| L2 | Token del nome PA nel testo **+** keyword forte (corruzione, appalti, tangente...) |
| L3 | Token del nome PA nel **titolo** + qualsiasi keyword di dominio |

Gli articoli che non superano nessun livello sono **esclusi** (nessun livello L4 "solo keyword senza PA").

### Precaricamento silenzioso

Quando l'utente seleziona una PA, la scansione RSS viene avviata **in background** insieme al caricamento degli articoli (`_rssPreloading = true`). Gli errori durante questa fase non sono mostrati all'utente: l'eventuale messaggio di errore compare solo se l'utente apre esplicitamente il tab Estrazione e la scansione fallisce.

Questo meccanismo evita il problema del "Errore durante la scansione RSS" che appariva al caricamento della pagina.

### Parametri configurabili

L'utente può modificare prima di avviare una nuova scansione:

| Parametro        | Default | Opzioni                    |
|------------------|---------|----------------------------|
| Articoli per feed | 15      | 5 / 10 / 15 / 20 / 30     |
| Giorni indietro  | 14      | 3 / 7 / 14 / 30 / 60      |

La cache Redis mantiene i risultati per evitare scansioni ripetute sulla stessa PA (TTL configurabile via variabile d'ambiente).

---

## Caching (Redis)

Tutti i dati passano per Redis prima di chiamare le API esterne:

| Endpoint         | Chiave cache         | TTL default |
|------------------|----------------------|-------------|
| `/articles`      | `articles:{cf}:{ts}` | 1 ora       |
| `/rss-scan`      | `rss:{cf}`           | 2 ore       |
| `/sentiment`     | `sentiment:{cf}:{ts}`| 1 ora       |
| `/predict`       | `predict:{cf}:{ts}`  | 4 ore       |
| `/timeline`      | `timeline:{cf}:{ts}` | 1 ora       |

---

## Avvio in sviluppo

### Prerequisiti
- Docker + Docker Compose
- File `.env` nella radice con le variabili necessarie:

```env
GROQ_API_KEY=gsk_...           # obbligatorio per DeepSearch e sentiment Groq
NEWSDATA_API_KEY=...           # opzionale (fallback su Google News)
```

### Avvio completo

```bash
# Avvia tutti i servizi core (DB, Redis, frontend, gdelt-analyzer)
docker compose -f docker-compose-dev.yml up -d \
  document-manager-db \
  redis \
  document-manager-ms \
  document-manager-mf \
  gdelt-news-analyzer

# Apri il browser
open http://localhost:4217
```

### Rebuild frontend (obbligatorio dopo modifiche al codice)

```bash
docker compose -f docker-compose-dev.yml build --no-cache document-manager-mf \
  && docker compose -f docker-compose-dev.yml up -d document-manager-mf
```

### Rebuild microservizio GDELT

```bash
docker compose -f docker-compose-dev.yml build --no-cache gdelt-news-analyzer \
  && docker compose -f docker-compose-dev.yml up -d gdelt-news-analyzer
```

---

## Struttura file rilevanti

```
Base-anac-dev/
├── document-manager-mf/src/app/components/gdelt-news-monitoring/
│   ├── gdelt-news-monitoring.component.ts     ← logica Angular (pipeline sentiment, RSS preload)
│   ├── gdelt-news-monitoring.component.html   ← template (tab, card unificati, phase bar)
│   └── gdelt-news-monitoring.component.scss   ← stili (blu Savoia #003DA5, layout)
│
└── gdelt-news-analyzer/
    ├── main.py                                ← entrypoint FastAPI
    ├── app/
    │   ├── config.py                          ← keyword, parametri, path
    │   ├── routes/
    │   │   └── news.py                        ← tutti gli endpoint REST
    │   └── services/
    │       ├── google_news_client.py          ← scraping Google News RSS
    │       ├── trafilatura_client.py          ← scansione feed RSS + filtro rilevanza
    │       ├── groq_sentiment.py              ← chiamata Groq LLM
    │       ├── redis_cache.py                 ← gestione cache Redis
    │       └── ml_predictor.py                ← modello ML predizione rischio
    └── requirements.txt
```

---

## Decisioni di progetto degne di nota

### Cache nginx disabilitata per JS/CSS

Il `Dockerfile` del frontend imposta `Cache-Control: no-cache, no-store` su tutti i file `.js` e `.css`. Questo è necessario perché Angular è compilato con `outputHashing: none` (richiesto per module federation con URL prevedibili): senza questa configurazione il browser servirebbe indefinitamente la versione precedente dopo ogni rebuild.

Le immagini mantengono invece `Cache-Control: public, immutable` con scadenza 1 anno.

### Nessuna persistenza su database

Il microservizio `gdelt-news-analyzer` usa esclusivamente Redis come storage temporaneo. Non c'è nessun database persistente (DuckDB è presente nel codice ma non utilizzato): tutti i dati vengono riacquisiti dalle API esterne ad ogni cache miss.

### Stima del tono per RSS

Gli articoli RSS non hanno un campo `tone` numerico (a differenza di quelli GDELT/Google News). La stima si basa sulle keyword trovate nel testo: più keyword "forti" (corruzione, tangente, ecc.) determinano un tono più negativo. Il floor è -5 per evitare che un singolo articolo con molte keyword distoorca eccessivamente la media.
