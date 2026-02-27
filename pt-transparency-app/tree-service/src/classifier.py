"""
Classificatore AT d.lgs. 33/2013 — mappa titoli/URL alle sezioni Tabella 1.
Nessuna dipendenza esterna (no thefuzz).
"""
import logging
import re
from typing import Optional
from urllib.parse import unquote

logger = logging.getLogger(__name__)

# ── Tabella 1 sezioni e keyword associati ─────────────────────────
TABELLA1: dict[str, dict] = {
    "1": {
        "label_l1": "Disposizioni generali",
        "subsections": {
            "1.1": {
                "label": "Piano triennale per la prevenzione della corruzione e della trasparenza",
                "keywords": [
                    "ptpct", "piano triennale", "prevenzione corruzione",
                    "piano anticorruzione",
                    "piano triennale di prevenzione",
                ],
            },
            "1.2": {
                "label": "Atti generali",
                "keywords": [
                    "atti generali", "statuto", "regolamento",
                    "codice disciplinare", "codice di comportamento",
                ],
            },
            "1.3": {
                "label": "Oneri informativi per cittadini e imprese",
                "keywords": ["oneri informativi", "modulistica", "moduli"],
            },
            "1.4": {
                "label": "Burocrazia zero",
                "keywords": ["burocrazia zero"],
            },
        },
    },
    "2": {
        "label_l1": "Organizzazione",
        "subsections": {
            "2.1": {
                "label": "Titolari di incarichi politici, di amministrazione, di direzione o di governo",
                "keywords": [
                    "incarichi politici", "organi indirizzo", "titolari politici",
                    "organi di indirizzo politico",
                    "titolari di incarichi politici",
                ],
            },
            "2.2": {
                "label": "Sanzioni per mancata comunicazione dei dati",
                "keywords": ["sanzioni", "mancata comunicazione"],
            },
            "2.3": {
                "label": "Rendiconti gruppi consiliari",
                "keywords": ["rendiconti", "gruppi consiliari"],
            },
            "2.4": {
                "label": "Articolazione degli uffici",
                "keywords": [
                    "articolazione uffici", "organigramma", "uffici",
                    "articolazione degli uffici", "rappresentazione grafica",
                    "portavoce", "organo collegiale",
                    "procedimenti disciplinari",
                ],
            },
            "2.5": {
                "label": "Telefono e posta elettronica",
                "keywords": [
                    "telefono", "posta elettronica", "pec", "email", "contatti",
                    "telefono e posta",
                ],
            },
        },
    },
    "3": {
        "label_l1": "Consulenti e collaboratori",
        "subsections": {
            "3.1": {
                "label": "Titolari di incarichi di collaborazione o consulenza",
                "keywords": [
                    "consulenti", "collaboratori", "incarichi consulenza",
                    "consulenti e collaboratori", "esperti",
                    "esperti pon",
                ],
            },
        },
    },
    "4": {
        "label_l1": "Personale",
        "subsections": {
            "4.1": {
                "label": "Titolari di incarichi dirigenziali amministrativi di vertice",
                "keywords": [
                    "dirigenti vertice", "direttore generale", "segretario generale",
                    "incarichi amministrativi di vertice",
                ],
            },
            "4.2": {
                "label": "Titolari di incarichi dirigenziali",
                "keywords": [
                    "dirigenti", "incarichi dirigenziali",
                    "posizioni organizzative",
                ],
            },
            "4.3": {
                "label": "Dirigenti cessati",
                "keywords": ["dirigenti cessati"],
            },
            "4.4": {
                "label": "Dotazione organica",
                "keywords": [
                    "dotazione organica", "conto annuale", "personale",
                    "personale non a tempo indeterminato",
                ],
            },
            "4.5": {
                "label": "Personale non a tempo indeterminato",
                "keywords": [
                    "tempo determinato", "non a tempo indeterminato",
                    "personale non a tempo",
                ],
            },
            "4.6": {
                "label": "Tassi di assenza",
                "keywords": ["tassi assenza", "assenze", "tassi di assenza"],
            },
            "4.7": {
                "label": "Incarichi conferiti e autorizzati ai dipendenti",
                "keywords": [
                    "incarichi dipendenti", "autorizzati dipendenti",
                    "incarichi conferiti e autorizzati",
                ],
            },
            "4.8": {
                "label": "Contrattazione collettiva",
                "keywords": ["contrattazione collettiva", "ccnl"],
            },
            "4.9": {
                "label": "Contrattazione integrativa",
                "keywords": ["contrattazione integrativa"],
            },
            "4.10": {
                "label": "OIV",
                "keywords": [
                    "oiv", "organismo indipendente valutazione",
                    "attestazioni oiv", "altri atti degli oiv",
                    "documento dell oiv",
                ],
            },
        },
    },
    "5": {
        "label_l1": "Bandi di concorso",
        "subsections": {},
    },
    "6": {
        "label_l1": "Performance",
        "subsections": {
            "6.1": {
                "label": "Sistema di misurazione e valutazione della Performance",
                "keywords": ["misurazione", "valutazione performance", "sistema di misurazione"],
            },
            "6.2": {
                "label": "Piano della Performance",
                "keywords": ["piano performance", "piano della performance"],
            },
            "6.3": {
                "label": "Relazione sulla Performance",
                "keywords": ["relazione performance", "relazione sulla performance"],
            },
            "6.4": {
                "label": "Ammontare complessivo dei premi",
                "keywords": ["premi", "ammontare premi", "ammontare complessivo dei premi"],
            },
            "6.5": {
                "label": "Dati relativi ai premi",
                "keywords": ["dati premi", "dati relativi ai premi"],
            },
        },
    },
    "7": {
        "label_l1": "Enti controllati",
        "subsections": {
            "7.1": {
                "label": "Enti pubblici vigilati",
                "keywords": ["enti pubblici vigilati"],
            },
            "7.2": {
                "label": "Società partecipate",
                "keywords": ["società partecipate", "societa partecipate"],
            },
            "7.3": {
                "label": "Enti di diritto privato controllati",
                "keywords": ["enti di diritto privato", "diritto privato controllati"],
            },
        },
    },
    "8": {
        "label_l1": "Attività e procedimenti",
        "subsections": {
            "8.1": {
                "label": "Tipologie di procedimento",
                "keywords": ["tipologie di procedimento", "tipologie procedimento"],
            },
            "8.2": {
                "label": "Dichiarazioni sostitutive e acquisizione d'ufficio dei dati",
                "keywords": [
                    "dichiarazioni sostitutive", "acquisizione d ufficio",
                    "acquisizione ufficio",
                ],
            },
        },
    },
    "9": {
        "label_l1": "Provvedimenti",
        "subsections": {
            "9.1": {
                "label": "Provvedimenti organi indirizzo politico",
                "keywords": [
                    "provvedimenti del consiglio", "provvedimenti consiglio",
                    "provvedimenti presidente", "atti e provvedimenti di competenza",
                    "atti e provvedimenti",
                ],
            },
            "9.2": {
                "label": "Provvedimenti dirigenti",
                "keywords": [
                    "provvedimenti dirigenti", "provvedimenti dei dirigenti",
                    "provvedimenti segretario generale", "provvedimenti segretario",
                ],
            },
        },
    },
    "10": {
        "label_l1": "Bandi di gara e contratti",
        "subsections": {},
    },
    "11": {
        "label_l1": "Sovvenzioni, contributi, sussidi, vantaggi economici",
        "subsections": {
            "11.1": {
                "label": "Criteri e modalità",
                "keywords": ["criteri e modalità", "criteri e modalita"],
            },
            "11.2": {
                "label": "Atti di concessione",
                "keywords": [
                    "atti di concessione", "concessione",
                    "sovvenzioni", "contributi", "sussidi",
                ],
            },
        },
    },
    "12": {
        "label_l1": "Bilanci",
        "subsections": {
            "12.1": {
                "label": "Bilancio preventivo e consuntivo",
                "keywords": [
                    "bilancio preventivo", "bilancio consuntivo",
                    "bilancio", "bilanci",
                ],
            },
            "12.2": {
                "label": "Piano degli indicatori e risultati attesi di bilancio",
                "keywords": [
                    "indicatori bilancio", "risultati attesi",
                    "piano degli indicatori", "piano indicatori",
                ],
            },
        },
    },
    "13": {
        "label_l1": "Beni immobili e gestione patrimonio",
        "subsections": {
            "13.1": {
                "label": "Patrimonio immobiliare",
                "keywords": ["patrimonio immobiliare", "beni immobili"],
            },
            "13.2": {
                "label": "Canoni di locazione o affitto",
                "keywords": ["canoni di locazione", "locazione", "affitto"],
            },
        },
    },
    "14": {
        "label_l1": "Controlli e rilievi sull'amministrazione",
        "subsections": {
            "14.1": {
                "label": "Organi di revisione amministrativa e contabile",
                "keywords": [
                    "organi di revisione", "revisione amministrativa",
                    "revisione contabile", "collegio dei revisori",
                ],
            },
            "14.2": {
                "label": "Corte dei conti",
                "keywords": ["corte dei conti"],
            },
        },
    },
    "15": {
        "label_l1": "Servizi erogati",
        "subsections": {},
    },
    "16": {
        "label_l1": "Pagamenti dell'amministrazione",
        "subsections": {
            "16.1": {
                "label": "Dati sui pagamenti",
                "keywords": ["dati sui pagamenti", "pagamenti"],
            },
            "16.2": {
                "label": "IBAN e pagamenti informatici",
                "keywords": ["iban", "pagamenti informatici"],
            },
            "16.3": {
                "label": "Indicatore di tempestività dei pagamenti",
                "keywords": [
                    "indicatore di tempestività", "tempestività pagamenti",
                    "indicatore tempestivit",
                ],
            },
            "16.4": {
                "label": "Ammontare complessivo dei debiti",
                "keywords": [
                    "ammontare complessivo dei debiti", "debiti",
                    "ammontare debiti",
                ],
            },
        },
    },
    "17": {
        "label_l1": "Opere pubbliche",
        "subsections": {
            "17.1": {
                "label": "Nuclei di valutazione e verifica degli investimenti pubblici",
                "keywords": [
                    "investimenti pubblici", "progetti investimento",
                    "progetti di investimento",
                ],
            },
            "17.2": {
                "label": "Acquisizione interesse opere incompiute",
                "keywords": [
                    "opere incompiute", "acquisizione interesse",
                    "mancata redazione",
                ],
            },
            "17.3": {
                "label": "Finanza di progetto",
                "keywords": ["finanza di progetto"],
            },
        },
    },
    "18": {
        "label_l1": "Pianificazione e governo del territorio",
        "subsections": {},
    },
    "19": {
        "label_l1": "Informazioni ambientali",
        "subsections": {},
    },
    "20": {
        "label_l1": "Interventi straordinari e di emergenza",
        "subsections": {},
    },
    "21": {
        "label_l1": "Altri contenuti",
        "subsections": {
            "21.1": {
                "label": "Prevenzione della Corruzione",
                "keywords": [
                    "prevenzione della corruzione", "prevenzione corruzione",
                    "whistleblowing", "whistleblower",
                    "segnalazioni di illecito", "segnalazioni illecito",
                    "responsabile della prevenzione",
                    "relazione del responsabile della prevenzione",
                    "regolamenti per la prevenzione",
                    "atti di accertamento delle violazioni",
                ],
            },
            "21.2": {
                "label": "Accesso civico",
                "keywords": [
                    "accesso civico", "foia", "registro degli accessi",
                    "registro accessi",
                ],
            },
            "21.3": {
                "label": "Accessibilità e Catalogo dei dati",
                "keywords": ["accessibilit", "catalogo dati", "open data", "metadati"],
            },
            "21.4": {
                "label": "Dati ulteriori",
                "keywords": [
                    "dati ulteriori", "protocolli di intesa",
                    "progetti twinning",
                ],
            },
        },
    },
}

# Extra keyword matching per L1 sections senza sotto-sezioni specifiche
L1_KEYWORDS: dict[str, list[str]] = {
    "5": [
        "bandi concorso", "concorso", "selezione", "assunzione",
        "bandi di concorso", "bandi di selezione", "archivio bandi",
        "servizio civile",
    ],
    "10": [
        "bandi gara", "contratti", "gara", "appalto", "appalti", "avviso",
        "bandi di gara", "scelta del contraente", "contraente",
        "contratti di sponsorizzazione", "sponsorizzazione",
        "collegio consultivo tecnico",
        "dibattito pubblico", "sistema di qualificazione",
        "gravi illeciti professionali",
    ],
    "15": [
        "servizi erogati", "carta servizi", "servizi",
        "affidamento servizi pubblici", "servizi pubblici locali",
    ],
    "18": ["pianificazione", "governo del territorio"],
    "19": ["informazioni ambientali", "ambiente"],
    "20": ["interventi straordinari", "emergenza"],
}

# ── Sezioni "fallback" (quando un item contiene "altri contenuti" nel titolo) ──
_ALTRI_CONTENUTI_SUBS: dict[str, str] = {
    "prevenzione della corruzione": "21.1",
    "accesso civico": "21.2",
    "accessibilit": "21.3",
    "catalogo di dati": "21.3",
    "dati ulteriori": "21.4",
    "autovetture": "21.4",
    "azioni di sensibilizzazione": "21.4",
}


def _normalize(text: str) -> str:
    """Normalizza testo per matching."""
    text = text.lower()
    # Normalize common accented chars to their base form
    for src, dst in [("à", "a"), ("è", "e"), ("é", "e"), ("ì", "i"), ("ò", "o"), ("ù", "u")]:
        text = text.replace(src, dst)
    text = re.sub(r'[_\-/]', ' ', text)
    text = re.sub(r'%[0-9a-f]{2}', ' ', text)  # strip URL-encoded chars
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def classify(title: str, url: str = "", path_text: str = "") -> dict:
    """
    Classifica un item AT rispetto alla Tabella 1 del d.lgs. 33/2013.

    Returns dict con:
      at_code_l1: str (es. "12")
      at_label_l1: str (es. "Bilanci")
      at_code_l2: str | None
      at_label_l2: str | None
      confidence: float (0-1)
      method: str
    """
    # Use only URL path (no domain) to avoid false-positive from domain keywords
    url_slug = ""
    if url:
        from urllib.parse import urlparse
        parsed = urlparse(unquote(url))
        url_slug = parsed.path or ""

    text = _normalize(f"{title} {url_slug} {path_text}")

    # ── "Altri contenuti - XYZ" pattern ──
    if "altri contenuti" in text:
        for needle, sub_code in _ALTRI_CONTENUTI_SUBS.items():
            if needle in text:
                parent_code = sub_code.split(".")[0]
                sec = TABELLA1.get(parent_code, {})
                sub = sec.get("subsections", {}).get(sub_code, {})
                return {
                    "at_code_l1": parent_code,
                    "at_label_l1": sec.get("label_l1", ""),
                    "at_code_l2": sub_code,
                    "at_label_l2": sub.get("label", ""),
                    "confidence": 0.85,
                    "method": "altri_contenuti_pattern",
                }
        # "Altri contenuti" generico → 21.4 "Dati ulteriori"
        sec = TABELLA1["21"]
        sub = sec["subsections"]["21.4"]
        return {
            "at_code_l1": "21",
            "at_label_l1": sec["label_l1"],
            "at_code_l2": "21.4",
            "at_label_l2": sub["label"],
            "confidence": 0.6,
            "method": "altri_contenuti_generic",
        }

    # ── 1. Exact L2 keyword matching (longest match first) ──
    best = None
    best_kw_len = 0
    for code, section in TABELLA1.items():
        for sub_code, sub in section.get("subsections", {}).items():
            for kw in sub.get("keywords", []):
                kw_low = kw.lower()
                if kw_low in text and len(kw_low) > best_kw_len:
                    best_kw_len = len(kw_low)
                    best = {
                        "at_code_l1": code,
                        "at_label_l1": section["label_l1"],
                        "at_code_l2": sub_code,
                        "at_label_l2": sub["label"],
                        "confidence": min(0.9, 0.6 + len(kw_low) / 40),
                        "method": "keyword_l2",
                    }

    if best and best["confidence"] >= 0.65:
        return best

    # ── 2. L1 label exact match ──
    for code, section in TABELLA1.items():
        label_norm = _normalize(section["label_l1"])
        if label_norm in text:
            return {
                "at_code_l1": code,
                "at_label_l1": section["label_l1"],
                "at_code_l2": None,
                "at_label_l2": None,
                "confidence": 0.75,
                "method": "label_l1",
            }

    # ── 3. L1 keyword matching ──
    best_l1 = None
    best_l1_kw_len = 0
    for code, keywords in L1_KEYWORDS.items():
        for kw in keywords:
            kw_low = kw.lower()
            if kw_low in text and len(kw_low) > best_l1_kw_len:
                best_l1_kw_len = len(kw_low)
                sec = TABELLA1[code]
                best_l1 = {
                    "at_code_l1": code,
                    "at_label_l1": sec["label_l1"],
                    "at_code_l2": None,
                    "at_label_l2": None,
                    "confidence": min(0.7, 0.5 + len(kw_low) / 30),
                    "method": "keyword_l1",
                }

    if best_l1 and best_l1["confidence"] >= 0.5:
        return best_l1

    # ── 4. Return L2 match even if low confidence ──
    if best:
        return best

    # ── 5. Unclassified ──
    return {
        "at_code_l1": None,
        "at_label_l1": None,
        "at_code_l2": None,
        "at_label_l2": None,
        "confidence": 0,
        "method": "none",
    }


def get_l1_order() -> list[tuple[str, str]]:
    """Returns ordered list of (code, label) for L1 sections."""
    codes = sorted(TABELLA1.keys(), key=lambda c: int(c))
    return [(c, TABELLA1[c]["label_l1"]) for c in codes]
