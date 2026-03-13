"""Sentiment analysis service"""
from textblob import TextBlob
import nltk
from typing import List, Dict, Tuple
from loguru import logger
from app.config import NEWS_KEYWORDS
import numpy as np

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

class SentimentAnalyzer:
    """Analyze sentiment and themes from news articles"""
    
    def __init__(self):
        self.correction_keywords = NEWS_KEYWORDS
    
    def analyze_article(self, title: str, text: str = "") -> Dict:
        """Analyze sentiment of a single article"""
        
        # Combine title and text for more accurate sentiment
        content = f"{title} {text}"
        
        blob = TextBlob(content)
        
        # TextBlob polarity: -1 (negative) to 1 (positive)
        # Convert to GDELT tone scale: -100 to +100
        tone = blob.sentiment.polarity * 100
        subjectivity = blob.sentiment.subjectivity
        
        # Extract themes/keywords
        themes = self._extract_themes(content.lower())
        risk_keywords = self._extract_risk_keywords(content.lower())
        
        return {
            "tone": round(tone, 2),
            "subjectivity": round(subjectivity, 2),
            "themes": themes,
            "risk_keywords": risk_keywords,
            "is_negative": tone < -10,
            "is_positive": tone > 10,
        }
    
    def analyze_batch(self, articles: List[Dict]) -> List[Dict]:
        """Analyze multiple articles"""
        results = []
        
        for article in articles:
            title = article.get("title", "")
            text = article.get("text", "")
            
            sentiment = self.analyze_article(title, text)
            
            # Merge with original article
            result = {**article, "sentiment": sentiment}
            results.append(result)
        
        return results
    
    def aggregate_sentiment(self, articles: List[Dict]) -> Dict:
        """Get aggregate statistics from multiple articles"""
        
        if not articles:
            return {
                "avg_tone": 0,
                "tone_distribution": {},
                "tone_std": 0,
                "top_themes": [],
                "top_keywords": [],
                "negative_ratio": 0,
                "positive_ratio": 0,
            }
        
        tones = [a.get("sentiment", {}).get("tone", 0) for a in articles]
        tone_avg = np.mean(tones)
        tone_std = np.std(tones)
        
        # Tone distribution
        tone_dist = self._create_tone_distribution(tones)
        
        # Aggregate themes and keywords
        all_themes = []
        all_keywords = []
        for a in articles:
            sent = a.get("sentiment", {})
            all_themes.extend(sent.get("themes", []))
            all_keywords.extend(sent.get("risk_keywords", []))
        
        top_themes = self._get_top_items(all_themes, 5)
        top_keywords = self._get_top_items(all_keywords, 8)
        
        negative_count = sum(1 for t in tones if t < -10)
        positive_count = sum(1 for t in tones if t > 10)
        
        return {
            "avg_tone": round(tone_avg, 2),
            "tone_std": round(tone_std, 2),
            "tone_distribution": tone_dist,
            "top_themes": top_themes,
            "top_keywords": top_keywords,
            "negative_ratio": round(negative_count / len(articles), 2),
            "positive_ratio": round(positive_count / len(articles), 2),
            "total_articles": len(articles),
        }
    
    def _extract_themes(self, text: str) -> List[str]:
        """Extract main themes from text"""
        themes = []
        
        theme_mapping = {
            "Corruzione": [
                "corruzione", "tangenti", "malaffare", "corrotto", "bustarella",
                "concussione", "peculato", "abuso d'ufficio", "trafficking"
            ],
            "Contratti Pubblici": [
                "appalti", "appalto", "gara", "gare d'appalto", "contratti pubblici",
                "aggiudicazione", "affidamento", "bando", "subappalto",
                "stazione appaltante", "codice degli appalti", "cig"
            ],
            "Frode": [
                "frode", "frodi", "irregolarità", "illecito", "truffa",
                "appropriazione indebita", "false fatture", "riciclaggio"
            ],
            "Indagine": [
                "inchiesta", "indagine", "arresto", "processo", "perquisizione",
                "intercettazione", "condanna", "rinvio a giudizio", "procura"
            ],
            "Pubblica Amministrazione": [
                "pubblica amministrazione", "ministero", "comune", "provincia",
                "regione", "ente pubblico", "dirigente", "funzionario", "anac"
            ],
        }
        
        for theme, keywords in theme_mapping.items():
            if any(kw in text for kw in keywords):
                themes.append(theme)
        
        return list(set(themes)) if themes else ["Altro"]
    
    def _extract_risk_keywords(self, text: str) -> List[str]:
        """Extract risk-related keywords"""
        risk_words = []
        
        all_risk_keywords = (
            self.correction_keywords["corruption"] +
            self.correction_keywords["fraud"] +
            self.correction_keywords["investigation"]
        )
        
        for kw in all_risk_keywords:
            if kw.lower() in text:
                risk_words.append(kw)
        
        return list(set(risk_words))
    
    def _create_tone_distribution(self, tones: List[float]) -> Dict[str, int]:
        """Create histogram of tone scores"""
        bins = {
            "Molto Negativo": 0,
            "Negativo": 0,
            "Neutro": 0,
            "Positivo": 0,
            "Molto Positivo": 0,
        }
        
        for tone in tones:
            if tone <= -50:
                bins["Molto Negativo"] += 1
            elif tone < -10:
                bins["Negativo"] += 1
            elif tone > 50:
                bins["Molto Positivo"] += 1
            elif tone > 10:
                bins["Positivo"] += 1
            else:
                bins["Neutro"] += 1
        
        return bins
    
    def _get_top_items(self, items: List[str], top_n: int) -> List[str]:
        """Get top N most frequent items"""
        from collections import Counter
        
        if not items:
            return []
        
        counts = Counter(items)
        return [item for item, _ in counts.most_common(top_n)]
    
    def get_coverage_trend(self, sentiment_history: List[Dict]) -> str:
        """Determine if coverage is increasing, decreasing, or stable"""
        
        if len(sentiment_history) < 2:
            return "stable"
        
        # Compare recent coverage with previous
        recent = len([s for s in sentiment_history[-7:] if s])  # Last 7 days
        previous = len([s for s in sentiment_history[-14:-7] if s])  # Previous 7 days
        
        if recent > previous * 1.2:
            return "In crescita"
        elif recent < previous * 0.8:
            return "In calo"
        else:
            return "Stabile"
