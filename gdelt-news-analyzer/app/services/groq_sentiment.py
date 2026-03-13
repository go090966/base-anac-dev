"""Groq-based sentiment analysis for Italian PA news.

Flusso:
  1. Riceve lista di titoli/snippet da NewsData.io o Google News
  2. Costruisce un prompt compatto per Groq (llama-3.3-70b)
  3. Groq restituisce: avg_tone (-100..+100), distribuzione categorica,
     temi principali, parole chiave, trend
  4. Risultato compatibile con SentimentResponse
"""
import os
import json
import httpx
from typing import List, Dict, Optional
from loguru import logger


GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"


class GroqSentimentService:
    """Analisi sentiment via Groq LLM su titoli/snippet di notizie."""

    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY", "")
        self.enabled = bool(self.api_key and self.api_key.strip())
        self.timeout = 45.0

    def _build_prompt(self, pa_name: str, articles: List[Dict]) -> str:
        """Costruisce il prompt per Groq con i titoli degli articoli."""
        lines = []
        for i, a in enumerate(articles[:40], 1):  # max 40 articoli per non sforare il context
            title = (a.get("title") or "").strip()
            desc = (a.get("description") or a.get("snippet") or "").strip()[:120]
            text = title
            if desc and desc.lower() != title.lower():
                text += f" — {desc}"
            if text:
                lines.append(f"{i}. {text}")

        articles_text = "\n".join(lines) if lines else "(nessun articolo disponibile)"

        return f"""Sei un analista di media italiani specializzato in pubblica amministrazione e anticorruzione.
Analizza il seguente elenco di titoli/snippet di notizie riguardanti "{pa_name}" e l'ambito corruzione/appalti/irregolarità nella PA italiana.

NOTIZIE:
{articles_text}

Rispondi SOLO con un oggetto JSON valido (nessun altro testo) con questa struttura:
{{
  "avg_tone": <numero da -100 a +100, negativo=problematico/critico, positivo=virtuoso/rassicurante, 0=neutro>,
  "tone_distribution": {{
    "Molto Negativo": <conteggio articoli con tono molto critico>,
    "Negativo": <conteggio articoli con tono negativo>,
    "Neutro": <conteggio articoli neutri o generici>,
    "Positivo": <conteggio articoli con tono positivo>,
    "Molto Positivo": <conteggio articoli con tono molto positivo>
  }},
  "top_themes": [<max 5 temi principali emersi, es. "Corruzione", "Appalti", "Indagine">],
  "top_keywords": [<max 8 parole chiave rilevanti estratte dai testi>],
  "coverage_trend": "<una di: 'In crescita' | 'Stabile' | 'In calo' | 'stable'>",
  "total_articles": <numero totale articoli analizzati>
}}"""

    async def analyze(self, pa_name: str, articles: List[Dict]) -> Optional[Dict]:
        """Chiama Groq per l'analisi sentiment. Ritorna dict compatibile con SentimentResponse o None."""
        if not self.enabled:
            logger.warning("Groq: API key non configurata, sentiment via Groq disabilitato")
            return None
        if not articles:
            logger.info("Groq sentiment: nessun articolo da analizzare")
            return None

        prompt = self._build_prompt(pa_name, articles)
        payload = {
            "model": GROQ_MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.1,
            "max_tokens": 600,
            "response_format": {"type": "json_object"},
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(GROQ_API_URL, json=payload, headers=headers)
                if resp.status_code == 429:
                    logger.warning("Groq: rate limit (429)")
                    return None
                if resp.status_code == 401:
                    logger.error("Groq: API key non valida (401)")
                    return None
                resp.raise_for_status()

                data = resp.json()
                raw_content = data["choices"][0]["message"]["content"]
                result = json.loads(raw_content)

                # Normalizza e valida i campi
                avg_tone = float(result.get("avg_tone", 0))
                avg_tone = max(-100, min(100, avg_tone))

                tone_dist = result.get("tone_distribution", {})
                # Assicura che tutte e 5 le chiavi siano presenti
                for key in ["Molto Negativo", "Negativo", "Neutro", "Positivo", "Molto Positivo"]:
                    tone_dist.setdefault(key, 0)

                themes = result.get("top_themes", [])[:5]
                keywords = result.get("top_keywords", [])[:8]
                trend = result.get("coverage_trend", "Stabile")
                total = int(result.get("total_articles", len(articles)))

                logger.info(
                    f"Groq sentiment per '{pa_name}': tone={avg_tone:.1f}, "
                    f"articoli={total}, temi={themes[:3]}"
                )
                return {
                    "avg_tone": round(avg_tone, 2),
                    "tone_distribution": tone_dist,
                    "top_themes": themes,
                    "top_keywords": keywords,
                    "coverage_trend": trend,
                    "total_articles": total,
                }

        except json.JSONDecodeError as e:
            logger.error(f"Groq sentiment: risposta non-JSON: {e}")
            return None
        except httpx.TimeoutException:
            logger.error("Groq sentiment: timeout")
            return None
        except Exception as e:
            logger.error(f"Groq sentiment: errore inatteso: {e}")
            return None
