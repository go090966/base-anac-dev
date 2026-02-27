# Requisiti Amministrazione Trasparente — d.lgs. 33/2013

> Documento di requisiti per la pubblicazione della struttura Amministrazione Trasparente nell'applicazione.

## Requisito principale

**L'applicazione deve:**

1. **Crawlare** la sezione Amministrazione Trasparente del sito istituzionale della PA (URL di trasparenza)
2. **Riorganizzare** i contenuti raccolti secondo la struttura prevista dal d.lgs. 14 marzo 2013, n. 33 (Allegato 1) e dalle linee guida ANAC
3. **Pubblicare** la struttura riorganizzata, non la struttura grezza del sito

**Non è consentito** mostrare all'utente la struttura così com'è sul sito della PA. La pubblicazione deve rispettare i dettami del d.lgs. 33/2013 indipendentemente da come la PA organizza i propri contenuti.

---

## Flusso dati

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  1. CRAWL                                                                   │
│     tree-service visita la sezione AT del sito PA                           │
│     → albero raw (struttura effettiva del sito)                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  2. INDICIZZAZIONE                                                           │
│     Trasformazione in nav docs (path_text, node_kind, ecc.)                  │
│     → bulk index su transparency-nav (Elasticsearch)                         │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  3. RIORGANIZZAZIONE                                                        │
│     _build_tree_tabella1_from_nav_docs() + _match_tabella1()                 │
│     → mappatura documenti su schema Allegato 1 d.lgs. 33/2013               │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│  4. PUBBLICAZIONE                                                            │
│     GET /tree/indexed?schema=tabella1                                        │
│     → albero conforme a d.lgs. 33/2013 verso UI                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## Ruolo degli indici Elasticsearch

| Indice | Scopo | Contenuto | Usato da |
|--------|-------|-----------|----------|
| **`transparency-nav`** | Fonte per riorganizzazione e pubblicazione | Nav docs: `node_id`, `parent_id`, `root_url`, `title`, `url`, `node_kind`, `path_text`, `path_labeled`. Un doc per nodo, costruiti dall'albero raw dopo il crawl. | `GET /tree/indexed` (schema=tabella1 e schema=raw) |
| **`transparency-tree`** | Indice parallelo (nodi durante crawl) | Doc per nodo con `node_id`, `parent_id`, `url`, `title`, `depth`, ecc. Scritti incrementalmente durante il BFS. | Non usato da `tree/indexed`; disponibile per diagnostica/analytics |

**Importante:** `GET /tree/indexed` legge **solo** da `transparency-nav`. Sia l'albero riorganizzato (tabella1) sia l'albero raw sono ricostruiti da `_build_tree_tabella1_from_nav_docs()` e `_build_tree_from_nav_docs()` rispettivamente, usando i nav docs.

---

## Schema tabella1 (Allegato 1 d.lgs. 33/2013)

Lo schema di pubblicazione è definito in `tree-service/src/api.py` nella funzione `_tabella1_spec()` e include:

- **L1 (macroaree)**: Disposizioni generali, Organizzazione, Consulenti e collaboratori, Personale, Bandi di concorso, Performance, Enti controllati, Attività e procedimenti, Provvedimenti, Controlli sulle imprese, Bandi di gara e contratti, Sovvenzioni/contributi/sussidi, Bilanci, Beni immobili, Controlli e rilievi, Servizi erogati, Pagamenti dell'amministrazione, Opere pubbliche, Pianificazione e governo del territorio, Informazioni ambientali, Strutture sanitarie private, Interventi straordinari, Altri contenuti

- **L2 (sottosezioni)**: es. "Bilancio preventivo e consuntivo" sotto Bilanci, "Articolazione degli uffici" sotto Organizzazione

La funzione `_match_tabella1()` associa ogni documento crawlato alle sezioni L1/L2 corrette (path-first matching + keyword fallback).

---

## Requisiti di conformità

1. **Ordine delle sezioni**: L'ordine L1/L2 deve rispettare l'Allegato 1.
2. **Completezza**: Tutte le sezioni obbligatorie devono essere presenti (anche vuote).
3. **Classificazione**: Ogni documento deve essere collocato nella sezione corretta secondo il d.lgs. 33/2013.
4. **Nessuna struttura grezza**: Con `schema=tabella1`, la UI non deve mostrare la struttura raw del sito come vista principale. Il raw tree può essere usato internamente per lazy loading dei figli di nodi tabella1.

---

## Metadati: foglia vs dettaglio

| Contesto | Requisito | Implementazione |
|----------|-----------|-----------------|
| **Foglia del documento** (lista file, riga documento) | Solo metadati **istanziati** (con valore effettivo) | `renderRequiredMetaBadges(node, true)` e `renderBusinessMetaBadges(node, true)` — nessun badge "mancante" o "n/d" |
| **Dettaglio del documento** (pannello preview, metadata-footer) | **Tutti** i metadati (come attualmente) | `renderRequiredMetaBadges(node)` e `renderBusinessMetaBadges(node)` — include "title mancante", "author mancante", "balance_status: n/d", ecc. |

Codice: `pt-scraper-bfs/web/app.js`, `pt-scraper-standalone/web/app.js` — parametro `instanziatiOnly` nelle funzioni badge.

---

## Documentazione correlata

| Documento | Contenuto |
|-----------|-----------|
| `docs/treeview-architecture.md` | Architettura TreeView, algoritmo crawl, indici ES |
| `docs/treeview-tabella1-fix.md` | Fix path-first matching per classificazione corretta |
| `pt-scraper-bfs/schemi di pubblicazione/SCHEMI_AT_MAPPING.md` | Mappa schemi ANAC (art. 13, 4-bis, 31) ↔ sezioni AT |
| `crawl4ai-main/PT-Crawl-Elatic/DOCS_PUBBLICAZIONE_SCHEMI_SOLUZIONE.md` | Classificazione documenti per estrazione JSON conforme |

---

## Codice di riferimento

| File | Funzione | Ruolo |
|------|----------|-------|
| `tree-service/src/api.py` | `_tabella1_spec()` | Definizione schema L1/L2 |
| `tree-service/src/api.py` | `_match_tabella1()` | Matching documenti → sezioni |
| `tree-service/src/api.py` | `_build_tree_tabella1_from_nav_docs()` | Costruzione albero riorganizzato |
| `tree-service/src/api.py` | `tree_indexed()` | Endpoint GET /tree/indexed?schema=tabella1 |
