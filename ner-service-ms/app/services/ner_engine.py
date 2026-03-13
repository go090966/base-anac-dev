"""
NER Engine basato su SpaCy it_core_news_lg.

Entità riconosciute dal modello italiano:
  PER   — Persona
  ORG   — Organizzazione / Ente
  LOC   — Luogo geografico
  GPE   — Entità geo-politica (città, nazione)
  LAW   — Legge / norma (solo in alcuni testi)
  MISC  — Miscellanea
  DATE  — Data
  MONEY — Importo monetario
"""

from __future__ import annotations

import re
from typing import Any

import spacy
from loguru import logger
from spacy import displacy


# Tipi di entità da esporre nelle risposte
_INTERESTING_LABELS = {"PER", "ORG", "LOC", "GPE", "LAW", "MISC"}


class NEREngine:
    """Wrapper leggero attorno al modello SpaCy."""

    def __init__(self, model: str = "it_core_news_lg") -> None:
        try:
            self._nlp = spacy.load(model)
        except OSError:
            logger.warning(f"Modello {model} non trovato, provo it_core_news_sm")
            self._nlp = spacy.load("it_core_news_sm")
        logger.info(f"SpaCy NLP pipeline: {self._nlp.pipe_names}")

    # ------------------------------------------------------------------
    # Analisi principale
    # ------------------------------------------------------------------

    def analyze(self, text: str, pa_name: str | None = None) -> dict[str, Any]:
        """
        Analizza il testo e restituisce:
          - entities: lista entità rilevate
          - pa_score: punteggio di correlazione con la PA (0.0–1.0)
          - displacy_html: HTML displacy per visualizzazione
        """
        doc = self._nlp(text[:50_000])  # max 50k caratteri per sicurezza

        entities = self._extract_entities(doc)
        pa_score = self._compute_pa_score(entities, pa_name) if pa_name else None
        html = self._displacy_html(doc)

        return {
            "entities": entities,
            "pa_score": pa_score,
            "displacy_html": html,
            "text_length": len(text),
            "sentence_count": len(list(doc.sents)),
        }

    def analyze_batch(
        self,
        articles: list[dict],
        pa_name: str | None = None,
    ) -> list[dict[str, Any]]:
        """
        Analizza una lista di articoli.
        Ogni articolo deve avere almeno 'title' o 'snippet'.
        Restituisce ogni articolo arricchito con campi NER.
        """
        results = []
        for art in articles:
            combined = " ".join(
                filter(
                    None,
                    [art.get("title", ""), art.get("snippet", ""), art.get("body", "")],
                )
            )
            if not combined.strip():
                results.append({**art, "entities": [], "pa_score": 0.0})
                continue

            analysis = self.analyze(combined, pa_name)
            results.append(
                {
                    **art,
                    "entities": analysis["entities"],
                    "pa_score": analysis["pa_score"],
                }
            )
        # Ordina per pa_score decrescente
        results.sort(key=lambda x: x.get("pa_score") or 0.0, reverse=True)
        return results

    # ------------------------------------------------------------------
    # Helpers privati
    # ------------------------------------------------------------------

    def _extract_entities(self, doc) -> list[dict]:
        seen: set[tuple] = set()
        entities = []
        for ent in doc.ents:
            if ent.label_ not in _INTERESTING_LABELS:
                continue
            key = (ent.text.strip(), ent.label_)
            if key in seen:
                continue
            seen.add(key)
            entities.append(
                {
                    "text": ent.text.strip(),
                    "label": ent.label_,
                    "start": ent.start_char,
                    "end": ent.end_char,
                    "description": spacy.explain(ent.label_) or ent.label_,
                }
            )
        return entities

    def _compute_pa_score(self, entities: list[dict], pa_name: str) -> float:
        """
        Score 0–1 che indica quanto il testo è correlato alla PA specificata.

        Logica:
          - +0.4 se il nome esatto della PA è tra le entità ORG/GPE
          - +0.3 se i token principali della PA compaiono tra le entità
          - +0.1 per ogni entità ORG aggiuntiva (max 0.2) → contesto istituzionale
          Totale max = 1.0
        """
        if not pa_name or not entities:
            return 0.0

        pa_lower = pa_name.lower()
        pa_tokens = _tokenize_pa(pa_name)

        score = 0.0
        org_count = 0

        for ent in entities:
            text_low = ent["text"].lower()
            label = ent["label"]

            # Presenza esatta del nome PA
            if pa_lower in text_low or text_low in pa_lower:
                score += 0.4
                continue

            # Token principali della PA presenti nell'entità
            if label in ("ORG", "GPE") and pa_tokens:
                matches = sum(1 for t in pa_tokens if t in text_low)
                if matches >= len(pa_tokens) * 0.5:
                    score += 0.3
                    continue

            # Contesto istituzionale generico
            if label == "ORG":
                org_count += 1

        score += min(org_count * 0.1, 0.2)
        return round(min(score, 1.0), 4)

    def _displacy_html(self, doc) -> str:
        """Restituisce snippet HTML displacy per NER (non renderizza la pagina completa)."""
        html = displacy.render(doc, style="ent", page=False, minify=True)
        # Rimuove eventuale tag svg (non utile per ent style)
        return html


# ------------------------------------------------------------------
# Utilities
# ------------------------------------------------------------------

_STOP_PA = {"comune", "città", "regione", "provincia", "città", "prefettura", "asl", "di", "del", "della", "dei", "degli", "delle"}


def _tokenize_pa(pa_name: str) -> list[str]:
    """Restituisce i token significativi del nome PA (rimuove stop words istituzionali)."""
    tokens = re.findall(r"\b\w{3,}\b", pa_name.lower())
    return [t for t in tokens if t not in _STOP_PA]
