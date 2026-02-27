# PDF Tester - Internet Archive

Applicazione Streamlit per la ricerca e il download di file PDF dall'Internet Archive (Wayback Machine).

## Caratteristiche

- Ricerca di file PDF archiviati su siti web specifici
- Filtri temporali per selezionare il periodo di archiviazione
- Visualizzazione dettagliata dei PDF trovati
- Download diretto dei file PDF
- Interfaccia web intuitiva

## Installazione

### Prerequisiti

- Python 3.8 o superiore
- pip (gestore pacchetti Python)

### Installazione delle dipendenze

1. Apri il terminale nella cartella dell'applicazione
2. Installa le dipendenze:

```bash
pip install -r requirements.txt
```

## Utilizzo

### Avvio dell'applicazione

```bash
streamlit run simple_pdf_tester.py
```

L'applicazione si aprirà automaticamente nel browser all'indirizzo `http://localhost:8501`

### Come usare l'applicazione

1. **Inserisci l'URL**: Inserisci l'URL del sito web da cui cercare PDF
   - **Importante**: Usa il wildcard `/*` alla fine dell'URL per cercare in tutte le sottopagine
   - Esempio: `https://www.sec.gov/*`

2. **Imposta i filtri temporali**: Seleziona il periodo di archiviazione desiderato

3. **Avvia la ricerca**: Clicca su "Cerca PDF" per iniziare la ricerca

4. **Visualizza i risultati**: I PDF trovati verranno mostrati con dettagli come:
   - URL originale
   - Data di archiviazione
   - Dimensione del file
   - Link per il download

### URL di esempio che funzionano

- `https://www.sec.gov/*` - Securities and Exchange Commission
- `https://www.whitehouse.gov/*` - Casa Bianca
- `https://www.treasury.gov/*` - Dipartimento del Tesoro USA

### Suggerimenti

- Usa sempre il wildcard `/*` alla fine dell'URL per migliori risultati
- I siti governamentali e istituzionali hanno spesso più PDF archiviati
- Prova diversi periodi temporali se non trovi risultati
- La ricerca può richiedere alcuni secondi per completarsi

## Risoluzione problemi

### L'applicazione non si avvia
- Verifica che Python sia installato correttamente
- Assicurati che tutte le dipendenze siano installate
- Controlla che la porta 8501 non sia già in uso

### Non trovo PDF
- Assicurati di usare il wildcard `/*` nell'URL
- Prova con URL di siti che probabilmente contengono PDF
- Verifica che il sito sia stato archiviato nel periodo selezionato

### Errori di download
- Alcuni file potrebbero non essere più disponibili
- Prova con un browser diverso
- Controlla la connessione internet

## Supporto

Per problemi o domande, controlla i log dell'applicazione nel terminale dove hai avviato Streamlit.