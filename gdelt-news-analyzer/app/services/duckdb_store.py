"""DuckDB storage service for news data"""
import duckdb
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
from loguru import logger
from app.config import DB_PATH

class NewsStore:
    """DuckDB storage for news sentiment and predictions"""
    
    def __init__(self):
        self.db_path = DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Initialize database tables"""
        try:
            conn = duckdb.connect(str(self.db_path))
            
            # News sentiment table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS news_sentiment (
                    id VARCHAR PRIMARY KEY,
                    codice_fiscale_sa VARCHAR,
                    article_date DATE,
                    title VARCHAR,
                    url VARCHAR,
                    source_domain VARCHAR,
                    source_country VARCHAR,
                    tone FLOAT,
                    themes VARCHAR[],
                    keywords VARCHAR[],
                    coverage_pct FLOAT,
                    language VARCHAR,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Predictions table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS news_predictions (
                    id VARCHAR PRIMARY KEY,
                    codice_fiscale_sa VARCHAR,
                    prediction_date DATE,
                    predicted_ci FLOAT,
                    confidence FLOAT,
                    drivers JSON,
                    interpretation VARCHAR,
                    warning VARCHAR,
                    model_version VARCHAR,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.close()
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Database initialization error: {str(e)}")
    
    def save_articles(self, pa_code: str, articles: List[Dict]) -> int:
        """Save news articles with sentiment"""
        try:
            conn = duckdb.connect(str(self.db_path))
            
            records = []
            for i, article in enumerate(articles):
                sentiment = article.get("sentiment", {})
                
                record = {
                    "id": f"{pa_code}_{article.get('url', '').replace('/', '_').replace(':', '')}_{i}",
                    "codice_fiscale_sa": pa_code,
                    "article_date": article.get("date", datetime.now().date()),
                    "title": article.get("title", ""),
                    "url": article.get("url", ""),
                    "source_domain": article.get("source", "unknown"),
                    "source_country": "IT",  # Default for Italian PA
                    "tone": sentiment.get("tone", 0),
                    "themes": sentiment.get("themes", []),
                    "keywords": sentiment.get("risk_keywords", []),
                    "coverage_pct": article.get("coverage", 0),
                    "language": article.get("language", "it"),
                }
                records.append(record)
            
            # Insert records
            for record in records:
                conn.execute("""
                    INSERT OR REPLACE INTO news_sentiment VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, [
                    record["id"], record["codice_fiscale_sa"], record["article_date"],
                    record["title"], record["url"], record["source_domain"],
                    record["source_country"], record["tone"], record["themes"],
                    record["keywords"], record["coverage_pct"], record["language"]
                ])
            
            conn.close()
            logger.info(f"Saved {len(records)} articles for PA {pa_code}")
            return len(records)
        
        except Exception as e:
            logger.error(f"Error saving articles: {str(e)}")
            return 0
    
    def save_prediction(self, pa_code: str, prediction: Dict) -> bool:
        """Save model prediction"""
        try:
            conn = duckdb.connect(str(self.db_path))
            
            conn.execute("""
                INSERT INTO news_predictions 
                (id, codice_fiscale_sa, prediction_date, predicted_ci, confidence, drivers, interpretation, warning, model_version)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                f"{pa_code}_{datetime.now().timestamp()}",
                pa_code,
                datetime.now().date(),
                prediction.get("predicted_ci", 0),
                prediction.get("confidence", 0),
                str(prediction.get("drivers", {})),
                prediction.get("interpretation", ""),
                prediction.get("warning", ""),
                prediction.get("model_version", "1.0.0")
            ])
            
            conn.close()
            logger.info(f"Saved prediction for PA {pa_code}")
            return True
        
        except Exception as e:
            logger.error(f"Error saving prediction: {str(e)}")
            return False
    
    def get_recent_articles(self, pa_code: str, days: int = 90) -> List[Dict]:
        """Get recent articles for PA"""
        try:
            conn = duckdb.connect(str(self.db_path))
            
            cutoff_date = (datetime.now() - timedelta(days=days)).date()
            
            results = conn.execute(f"""
                SELECT 
                    url, title, article_date, source_domain, source_country, 
                    tone, language, themes, keywords
                FROM news_sentiment
                WHERE codice_fiscale_sa = ? AND article_date >= ?
                ORDER BY article_date DESC
                LIMIT 100
            """, [pa_code, cutoff_date]).fetchall()
            
            conn.close()
            
            articles = []
            for row in results:
                articles.append({
                    "url": row[0],
                    "title": row[1],
                    "date": row[2],
                    "source_domain": row[3],
                    "source_country": row[4],
                    "tone": row[5],
                    "language": row[6],
                    "themes": row[7],
                    "keywords": row[8]
                })
            
            return articles
        
        except Exception as e:
            logger.error(f"Error fetching articles: {str(e)}")
            return []
    
    def get_sentiment_timeline(self, pa_code: str, days: int = 90) -> List[Dict]:
        """Get sentiment timeline (grouped by day)"""
        try:
            conn = duckdb.connect(str(self.db_path))
            
            cutoff_date = (datetime.now() - timedelta(days=days)).date()
            
            results = conn.execute(f"""
                SELECT 
                    article_date,
                    COUNT(*) as article_count,
                    AVG(tone) as avg_tone,
                    MIN(tone) as min_tone,
                    MAX(tone) as max_tone
                FROM news_sentiment
                WHERE codice_fiscale_sa = ? AND article_date >= ?
                GROUP BY article_date
                ORDER BY article_date ASC
            """, [pa_code, cutoff_date]).fetchall()
            
            conn.close()
            
            timeline = []
            for row in results:
                timeline.append({
                    "date": str(row[0]),
                    "articles_count": row[1],
                    "avg_tone": row[2],
                    "min_tone": row[3],
                    "max_tone": row[4]
                })
            
            return timeline
        
        except Exception as e:
            logger.error(f"Error fetching timeline: {str(e)}")
            return []
    
    def get_latest_prediction(self, pa_code: str) -> Optional[Dict]:
        """Get most recent prediction for PA"""
        try:
            conn = duckdb.connect(str(self.db_path))
            
            result = conn.execute(f"""
                SELECT predicted_ci, confidence, drivers, interpretation, warning, created_at
                FROM news_predictions
                WHERE codice_fiscale_sa = ?
                ORDER BY created_at DESC
                LIMIT 1
            """, [pa_code]).fetchall()
            
            conn.close()
            
            if result:
                row = result[0]
                return {
                    "predicted_ci": row[0],
                    "confidence": row[1],
                    "drivers": row[2],
                    "interpretation": row[3],
                    "warning": row[4],
                    "created_at": row[5]
                }
            
            return None
        
        except Exception as e:
            logger.error(f"Error fetching prediction: {str(e)}")
            return None
    
    def get_statistics(self, pa_code: str, days: int = 90) -> Dict:
        """Get overall statistics for PA"""
        try:
            conn = duckdb.connect(str(self.db_path))
            
            cutoff_date = (datetime.now() - timedelta(days=days)).date()
            
            result = conn.execute(f"""
                SELECT 
                    COUNT(*) as total_articles,
                    AVG(tone) as avg_tone,
                    STDDEV(tone) as tone_stddev,
                    MIN(tone) as min_tone,
                    MAX(tone) as max_tone,
                    COUNT(CASE WHEN tone < -10 THEN 1 END) as negative_articles,
                    COUNT(CASE WHEN tone > 10 THEN 1 END) as positive_articles
                FROM news_sentiment
                WHERE codice_fiscale_sa = ? AND article_date >= ?
            """, [pa_code, cutoff_date]).fetchall()
            
            conn.close()
            
            if result:
                row = result[0]
                return {
                    "total_articles": row[0] or 0,
                    "avg_tone": float(row[1]) if row[1] else 0,
                    "tone_stddev": float(row[2]) if row[2] else 0,
                    "min_tone": float(row[3]) if row[3] else 0,
                    "max_tone": float(row[4]) if row[4] else 0,
                    "negative_articles": row[5] or 0,
                    "positive_articles": row[6] or 0,
                }
            
            return {
                "total_articles": 0,
                "avg_tone": 0,
                "tone_stddev": 0,
                "min_tone": 0,
                "max_tone": 0,
                "negative_articles": 0,
                "positive_articles": 0,
            }
        
        except Exception as e:
            logger.error(f"Error fetching statistics: {str(e)}")
            return {}
