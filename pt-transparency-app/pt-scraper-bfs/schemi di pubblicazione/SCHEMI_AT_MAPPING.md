# Mappa Schema ANAC ↔ Sezioni Amministrazione Trasparente

> Aggiornato: 16 febbraio 2026

## Schemi disponibili (3 file JSON Schema, draft-07)

Cartella: `schemi di pubblicazione/Schemi XML, JSON e specifiche tecniche/JSON/`

| Schema | Articolo | Sezione AT primaria | File |
|---|---|---|---|
| **art13-v2.0.0** | Art. 13 d.lgs. 33/2013 | **Organizzazione** | `art13-v2.0.0.schema.json` |
| **art4-bis-v1.0.0** | Art. 4-bis d.lgs. 33/2013 | **Pagamenti dell'amministrazione** | `art4-bis-v1.0.0.schema.json` |
| **art31-v1.0.0** | Art. 31 d.lgs. 33/2013 | **Controlli e rilievi sull'amministrazione** | `art31-v1.0.0.schema.json` |

---

## Dettaglio sotto-varianti per schema

### art13-v2.0.0 — Organizzazione PA

Lo schema usa `oneOf` a livello root per selezionare **una sola** delle tre varianti:

| Variante (`oneOf`) | Proprietà root | Soggetti | Dati richiesti |
|---|---|---|---|
| Pubbliche Amministrazioni | `schemaPubblicheAmministrazioni` | PA ex art. 1, c. 2, d.lgs. 165/2001; Autorità indipendenti | Organi di indirizzo politico (array) + organigramma (URL) |
| Ordini e collegi professionali | `schemaOrdiniCollegiProf` | Ordini/collegi nazionali e territoriali (del. ANAC 777/2021) | Organigramma (URL) + contatti (tel + email/PEC) |
| Società/Enti in controllo pubblico | `schemaSocietaEdEnti` | Società controllo pubblico, Enti diritto privato, Enti pubblici economici (del. ANAC 1134/2017) | Organi di amministrazione e gestione (array) |

Strutture comuni art13:
- `OrganoIstituzionaleTypeDef`: denominazione, competenze, contatti, uffici[]
- `ArticolazioneUfficioTypeDef`: dirigenziale (bool), denominazione, competenze, nominativo/qualifica dirigente
- `ContattiTypeDef`: recapitoTelefonico (obbligatorio), postaElettronicaOrdinaria / postaElettronicaCertificata (almeno uno)

### art4-bis-v1.0.0 — Trasparenza risorse pubbliche (Pagamenti)

| Campo | Descrizione |
|---|---|
| `ambitoTemporaleDiRiferimento` | Anno (2000–9999) + trimestre (1–4) |
| `sintesiPagamenti[]` | Array di pagamenti, ciascuno con `oneOf`: |
| → `uscitaCorrente` | Enum: Acquisto beni/servizi, Contributi esercizio, Interessi passivi, Altre spese finanziarie, Altre spese correnti |
| → `uscitaInContoCapitale` | Enum: Investimenti beni materiali/immateriali/finanziari, Contributi conto capitale, Altre spese conto capitale |
| `importo` | Decimale ≥ 0.01 |
| `beneficiario` | CF persona giuridica (11 cifre) oppure "Soggetto privato" |

### art31-v1.0.0 — Controlli e rilievi

Lo schema usa `oneOf` su `controlliERilievi` per selezionare **una sola** delle quattro varianti:

| Variante (`oneOf`) | Proprietà | Dati richiesti |
|---|---|---|
| Atti OIV | `attiOrganoIndipendenteDiValidazione` | Doc. validazione relazione performance + Relazione funzionamento sistema valutazione (data + URL ciascuno) |
| Organismi di valutazione analoghi | `attiOrganismiDiValutazioneAnaloghi` | Array di atti pubblicati (data + URL ciascuno) |
| Organi di revisione | `attiOrganiDiRevisione` | Relazione bilancio previsione/budget e/o Relazione conto consuntivo (data + URL) — `oneOf` con 3 combinazioni |
| Organi di controllo (Corte dei Conti) | `attiOrganiDiControllo` | Array rilievi: data, oggetto (Organizzazione/Attività/Entrambe), esito (Recepito/Non recepito/Parzialmente), URL |

---

## Struttura comune a tutti gli schemi

Ogni schema include un blocco `intestazione`:

```json
{
  "intestazione": {
    "amministrazione": {
      "codiceFiscale": "12345678901",   // CF persona giuridica, 11 cifre (obbligatorio)
      "denominazione": "...",            // max 256 char (opzionale)
      "ambitoSoggettivo": "Si"           // art13: Si/Parzialmente/No
      // oppure "ambito": "Soggetto tenuto all'obbligo di pubblicazione"  (art4-bis, art31)
    },
    "dataPubblicazione": "22/10/2024",   // GG/MM/AAAA (obbligatorio)
    "dataUltimaModifica": "22/10/2024",  // GG/MM/AAAA (art13 obbligatorio)
    "annoDiRiferimento": 2024            // intero 2000–9999 (art13 opzionale)
  }
}
```

---

## Sezioni AT coperte dagli schemi

```
Amministrazione Trasparente (root)
├── 📁 Organizzazione                        ← art13-v2.0.0 ✅
├── 📁 Consulenti e collaboratori            ← ❌ nessuno schema
├── 📁 Personale                             ← ❌ (art13 fornisce dati parziali su dirigenti)
├── 📁 Bandi di gara e contratti             ← ❌ nessuno schema
├── 📁 Sovvenzioni, contributi, sussidi      ← ❌ nessuno schema
├── 📁 Bilanci                               ← ❌ (art31 organi revisione fornisce dati correlati)
├── 📁 Beni immobili e gestione patrimonio   ← ❌ nessuno schema
├── 📁 Controlli e rilievi                   ← art31-v1.0.0 ✅
├── 📁 Pagamenti dell'amministrazione        ← art4-bis-v1.0.0 ✅
├── 📁 Performance                           ← ❌ nessuno schema
├── 📁 Atti generali                         ← ❌ nessuno schema
├── 📁 Provvedimenti                         ← ❌ nessuno schema
└── 📁 Altri contenuti                       ← ❌ nessuno schema
```

**Copertura**: 3/13 sezioni di primo livello hanno uno schema JSON strutturato ANAC.

---

## Sezioni AT senza schema — dettaglio normativo

| Sezione AT | Contenuto tipico | Articoli d.lgs. 33/2013 |
|---|---|---|
| Atti generali | Statuti, regolamenti, atti amministrativi generali | Art. 12 |
| Consulenti e collaboratori | Incarichi esterni, CV, compensi | Art. 15 |
| Personale | Dirigenti, dotazione organica, assenze, CV | Artt. 14, 16, 17 |
| Bandi di gara e contratti | CIG, esiti, affidamenti | Artt. 23, 37 |
| Sovvenzioni, contributi | Criteri, elenchi beneficiari, importi | Artt. 26, 27 |
| Bilanci | Preventivo, consuntivo, piano indicatori | Art. 29 |
| Beni immobili / patrimonio | Canoni, gestione | Art. 30 |
| Performance | Piano, relazione, ammontare premi | Art. 20 |
| Provvedimenti | Delibere, determine | Artt. 23, 25 |
| Altri contenuti | Anticorruzione, accesso civico, whistleblowing | Vari |

---

## File di esempio disponibili

| File | Schema di riferimento | Variante |
|---|---|---|
| `Es. JSON/art13_pubbliche_amministrazioni.json` | art13-v2.0.0 | schemaPubblicheAmministrazioni |
| `Es. JSON/art13_ordini_collegi_prof.json` | art13-v2.0.0 | schemaOrdiniCollegiProf |
| `Es. JSON/art13_soc_controllo_pub.json` | art13-v2.0.0 | schemaSocietaEdEnti |
| `TEST/art13_pubbliche_amministrazioni.json` | art13-v2.0.0 | schemaPubblicheAmministrazioni |
| `XML/art13_pubb_amm.xml` | art13 XSD | PA |
| `XML/art13_ord_prof.xml` | art13 XSD | Ordini professionali |
| `XML/art13_soc_enti.xml` | art13 XSD | Società/Enti |
| `XML/art19_pubb_amm.xml` | art19 XSD | PA |
| `XML/art19_soc_enti.xml` | art19 XSD | Società/Enti |
| `XML/art4-bis_81002370922_20240912.xml` | art4-bis XSD | Pagamento reale |
