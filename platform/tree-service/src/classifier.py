"""Classificatore d.lgs. 33/2013 — mappa URL a sezioni Tabella 1."""
import logging
import re
from typing import Optional
from urllib.parse import unquote

from thefuzz import fuzz

logger = logging.getLogger(__name__)

# ── Tabella 1 sezioni e keyword associati ─────────────────────────
TABELLA1 = {
    "1": {
        "label_l1": "Disposizioni generali",
        "subsections": {
            "1.1": {"label": "Piano triennale per la prevenzione della corruzione e della trasparenza",
                     "keywords": ["ptpct", "piano triennale", "prevenzione corruzione", "anticorruzione", "piano anticorruzione"]},
            "1.2": {"label": "Atti generali",
                     "keywords": ["atti generali", "statuto", "regolamento", "codice disciplinare", "codice di comportamento"]},
            "1.3": {"label": "Oneri informativi per cittadini e imprese",
                     "keywords": ["oneri informativi", "modulistica", "moduli"]},
            "1.4": {"label": "Burocrazia zero",
                     "keywords": ["burocrazia zero"]},
        },
    },
    "2": {
        "label_l1": "Organizzazione",
        "subsections": {
            "2.1": {"label": "Titolari di incarichi politici",
                     "keywords": ["incarichi politici", "organi indirizzo", "titolari politici"]},
            "2.2": {"label": "Sanzioni per mancata comunicazione dei dati",
                     "keywords": ["sanzioni", "mancata comunicazione"]},
            "2.3": {"label": "Rendiconti gruppi consiliari",
                     "keywords": ["rendiconti", "gruppi consiliari"]},
            "2.4": {"label": "Articolazione degli uffici",
                     "keywords": ["articolazione uffici", "organigramma", "uffici"]},
            "2.5": {"label": "Telefono e posta elettronica",
                     "keywords": ["telefono", "posta elettronica", "pec", "email", "contatti"]},
        },
    },
    "3": {
        "label_l1": "Consulenti e collaboratori",
        "subsections": {
            "3.1": {"label": "Titolari di incarichi di collaborazione o consulenza",
                     "keywords": ["consulenti", "collaboratori", "incarichi consulenza", "collaborazione"]},
        },
    },
    "4": {
        "label_l1": "Personale",
        "subsections": {
            "4.1": {"label": "Titolari di incarichi dirigenziali amministrativi di vertice",
                     "keywords": ["dirigenti vertice", "direttore generale", "segretario generale"]},
            "4.2": {"label": "Titolari di incarichi dirigenziali",
                     "keywords": ["dirigenti", "incarichi dirigenziali"]},
            "4.3": {"label": "Dirigenti cessati",
                     "keywords": ["dirigenti cessati"]},
            "4.4": {"label": "Dotazione organica",
                     "keywords": ["dotazione organica", "conto annuale", "personale"]},
            "4.5": {"label": "Personale non a tempo indeterminato",
                     "keywords": ["tempo determinato", "non a tempo indeterminato"]},
            "4.6": {"label": "Tassi di assenza",
                     "keywords": ["tassi assenza", "assenze"]},
            "4.7": {"label": "Incarichi conferiti e autorizzati ai dipendenti",
                     "keywords": ["incarichi dipendenti", "autorizzati dipendenti"]},
            "4.8": {"label": "Contrattazione collettiva",
                     "keywords": ["contrattazione collettiva", "ccnl"]},
            "4.9": {"label": "Contrattazione integrativa",
                     "keywords": ["contrattazione integrativa"]},
            "4.10": {"label": "OIV",
                      "keywords": ["oiv", "organismo indipendente valutazione"]},
        },
    },
    "5": {
        "label_l1": "Bandi di concorso",
        "subsections": {},
    },
    "6": {
        "label_l1": "Performance",
        "subsections": {
            "6.1": {"label": "Sistema di misurazione e valutazione",
                     "keywords": ["misurazione", "valutazione performance"]},
            "6.2": {"label": "Piano della Performance",
                     "keywords": ["piano performance"]},
            "6.3": {"label": "Relazione sulla Performance",
                     "keywords": ["relazione performance"]},
            "6.4": {"label": "Ammontare complessivo dei premi",
                     "keywords": ["premi", "ammontare premi"]},
            "6.5": {"label": "Dati relativi ai premi",
                     "keywords": ["dati premi"]},
        },
    },
    "7": {
        "label_l1": "Enti controllati",
        "subsections": {},
    },
    "8": {
        "label_l1": "Attività e procedimenti",
        "subsections": {},
    },
    "9": {
        "label_l1": "Provvedimenti",
        "subsections": {},
    },
    "10": {
        "label_l1": "Bandi di gara e contratti",
        "subsections": {},
    },
    "11": {
        "label_l1": "Sovvenzioni, contributi, sussidi, vantaggi economici",
        "subsections": {},
    },
    "12": {
        "label_l1": "Bilanci",
        "subsections": {
            "12.1": {"label": "Bilancio preventivo e consuntivo",
                      "keywords": ["bilancio preventivo", "bilancio consuntivo", "bilancio"]},
            "12.2": {"label": "Piano degli indicatori e risultati attesi di bilancio",
                      "keywords": ["indicatori bilancio", "risultati attesi"]},
        },
    },
    "13": {
        "label_l1": "Beni immobili e gestione patrimonio",
        "subsections": {},
    },
    "14": {
        "label_l1": "Controlli e rilievi sull'amministrazione",
        "subsections": {},
    },
    "15": {
        "label_l1": "Servizi erogati",
        "subsections": {},
    },
    "16": {
        "label_l1": "Pagamenti dell'amministrazione",
        "subsections": {},
    },
    "17": {
        "label_l1": "Opere pubbliche",
        "subsections": {},
    },
    "18": {
        "label_l1": "Informazioni ambientali",
        "subsections": {},
    },
    "19": {
        "label_l1": "Altri contenuti",
        "subsections": {
            "19.1": {"label": "Prevenzione della Corruzione",
                      "keywords": ["prevenzione corruzione", "whistleblowing"]},
            "19.2": {"label": "Accesso civico",
                      "keywords": ["accesso civico", "foia"]},
            "19.3": {"label": "Accessibilità e Catalogo dei dati",
                      "keywords": ["accessibilità", "catalogo dati", "open data"]},
            "19.4": {"label": "Dati ulteriori",
                      "keywords": ["dati ulteriori"]},
        },
    },
}

# Keyword extra per matching L1 (sezioni principali senza sotto-sezioni)
L1_KEYWORDS = {
    "5": ["bandi concorso", "concorso", "selezione", "assunzione"],
    "7": ["enti controllati", "società partecipate", "partecipazioni"],
    "8": ["attività", "procedimenti", "procedimento amministrativo"],
    "9": ["provvedimenti", "delibere", "determine"],
    "10": ["bandi gara", "contratti", "gara", "appalto", "appalti", "avviso"],
    "11": ["sovvenzioni", "contributi", "sussidi", "vantaggi economici"],
    "13": ["beni immobili", "patrimonio immobiliare", "patrimonio"],
    "14": ["controlli", "rilievi", "corte dei conti"],
    "15": ["servizi erogati", "carta servizi", "servizi"],
    "16": ["pagamenti", "iban", "indicatore tempestività"],
    "17": ["opere pubbliche", "lavori pubblici"],
    "18": ["informazioni ambientali", "ambiente"],
}


def classify_url(url: str, title: str = "", path_text: str = "") -> dict:
    """
    Classifica una URL rispetto alla Tabella 1 del d.lgs. 33/2013.

    Usa 3 metodi in cascata:
    1. Path matching: cerca sezioni note nel path URL
    2. Keyword matching: cerca keyword nel path/titolo
    3. Fuzzy matching: usa distanza fuzzy per match approssimati

    Returns dict con at_section_l1, at_section_l2, confidence, match_method
    """
    text = _normalize(f"{path_text} {title} {unquote(url)}")

    # 1. Path matching — cerca pattern "/amministrazione-trasparente/sezione/"
    result = _match_path(text)
    if result and result["confidence"] >= 0.7:
        return result

    # 2. Keyword matching esatto
    result = _match_keywords(text)
    if result and result["confidence"] >= 0.5:
        return result

    # 3. Fuzzy matching
    result = _match_fuzzy(text)
    if result and result["confidence"] >= 0.4:
        return result

    return {
        "at_section_l1": None,
        "at_section_l2": None,
        "confidence": 0,
        "match_method": "none",
        "path_text": path_text or url,
    }


def _normalize(text: str) -> str:
    """Normalizza testo per matching."""
    text = text.lower()
    text = re.sub(r'[_\-/]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _match_path(text: str) -> Optional[dict]:
    """Match basato su pattern nel path URL."""
    # Cerchiamo pattern tipo "amministrazione-trasparente/sezione"
    for code, section in TABELLA1.items():
        label_norm = _normalize(section["label_l1"])
        if label_norm in text:
            # Trovato L1, cerchiamo L2
            for sub_code, sub in section.get("subsections", {}).items():
                sub_norm = _normalize(sub["label"])
                if sub_norm in text:
                    return {
                        "at_section_l1": section["label_l1"],
                        "at_section_l2": sub["label"],
                        "confidence": 0.9,
                        "match_method": "path_exact",
                        "path_text": text.strip(),
                    }

            return {
                "at_section_l1": section["label_l1"],
                "at_section_l2": None,
                "confidence": 0.7,
                "match_method": "path_l1",
                "path_text": text.strip(),
            }

    return None


def _match_keywords(text: str) -> Optional[dict]:
    """Match basato su keyword."""
    best = None
    best_score = 0

    for code, section in TABELLA1.items():
        for sub_code, sub in section.get("subsections", {}).items():
            for kw in sub.get("keywords", []):
                if kw.lower() in text:
                    score = len(kw) / (len(text) + 1)  # più la keyword è lunga, meglio
                    normalized_score = min(0.8, 0.5 + score * 5)
                    if normalized_score > best_score:
                        best_score = normalized_score
                        best = {
                            "at_section_l1": section["label_l1"],
                            "at_section_l2": sub["label"],
                            "confidence": normalized_score,
                            "match_method": "keyword",
                            "path_text": text.strip(),
                        }

        # L1 keywords
        for kw in L1_KEYWORDS.get(code, []):
            if kw.lower() in text:
                score = len(kw) / (len(text) + 1)
                normalized_score = min(0.7, 0.5 + score * 3)
                if normalized_score > best_score:
                    best_score = normalized_score
                    best = {
                        "at_section_l1": section["label_l1"],
                        "at_section_l2": None,
                        "confidence": normalized_score,
                        "match_method": "keyword_l1",
                        "path_text": text.strip(),
                    }

    return best


def _match_fuzzy(text: str) -> Optional[dict]:
    """Match fuzzy con thefuzz."""
    best = None
    best_score = 0

    for code, section in TABELLA1.items():
        for sub_code, sub in section.get("subsections", {}).items():
            label_norm = _normalize(sub["label"])
            ratio = fuzz.partial_ratio(label_norm, text)
            if ratio > best_score and ratio >= 60:
                best_score = ratio
                best = {
                    "at_section_l1": section["label_l1"],
                    "at_section_l2": sub["label"],
                    "confidence": ratio / 100 * 0.7,  # scala a max 0.7
                    "match_method": "fuzzy",
                    "path_text": text.strip(),
                }

        # L1 fuzzy
        label_norm = _normalize(section["label_l1"])
        ratio = fuzz.partial_ratio(label_norm, text)
        if ratio > best_score and ratio >= 70:
            best_score = ratio
            best = {
                "at_section_l1": section["label_l1"],
                "at_section_l2": None,
                "confidence": ratio / 100 * 0.6,
                "match_method": "fuzzy_l1",
                "path_text": text.strip(),
            }

    return best
