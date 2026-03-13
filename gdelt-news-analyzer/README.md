# GDELT News Analyzer

Autonomous microservice for news intelligence and corruption index prediction on Italian Public Administrations (PA).

## Features

- 🌐 **GDELT Integration**: Full-text search across global news in 65 languages
- 😊 **Sentiment Analysis**: Tone distribution, keywords extraction, theme detection
- 📈 **Timeline Analytics**: Coverage volume and sentiment trends over time
- 🤖 **ML Predictions**: Corruption index prediction based on news sentiment
- 💾 **DuckDB Storage**: Persistent storage of news data and predictions
- 🔄 **Async Processing**: Non-blocking API calls with asyncio

## API Endpoints

### GET /api/news/timeline
Get news coverage timeline for a PA
```bash
curl "http://localhost:9001/api/news/timeline?codice_fiscale_sa=XX123&timespan=90d"
```

**Parameters:**
- `codice_fiscale_sa` (required): PA fiscal code
- `timespan` (optional): "90d", "1m", "3m" (default: "90d")
- `keywords` (optional): Custom keywords to search

**Response:**
```json
{
  "codice_fiscale_sa": "XX123",
  "dates": ["2026-01-01", ...],
  "coverage_volume": [2.3, 1.8, ...],
  "articles_count": [45, 38, ...]
}
```

### GET /api/news/sentiment
Get sentiment analysis and risk themes
```bash
curl "http://localhost:9001/api/news/sentiment?codice_fiscale_sa=XX123"
```

**Response:**
```json
{
  "codice_fiscale_sa": "XX123",
  "avg_tone": -3.2,
  "tone_distribution": {
    "Very Negative": 34,
    "Negative": 45,
    "Neutral": 15,
    "Positive": 5,
    "Very Positive": 1
  },
  "top_themes": ["CORRUPTION", "FRAUD", "PROCUREMENT"],
  "top_keywords": ["tangenti", "frodi", "appalti"],
  "coverage_trend": "increasing"
}
```

### GET /api/news/articles
Get recent articles with risk keywords
```bash
curl "http://localhost:9001/api/news/articles?codice_fiscale_sa=XX123&limit=10"
```

**Parameters:**
- `codice_fiscale_sa` (required): PA fiscal code
- `limit` (optional): Max articles (1-100, default: 10)
- `days` (optional): Lookback period (default: 90)

**Response:**
```json
{
  "codice_fiscale_sa": "XX123",
  "articles": [
    {
      "url": "https://...",
      "title": "...",
      "date": "2026-02-27",
      "tone": -8,
      "source_domain": "corriere.it",
      "themes": ["CORRUPTION"],
      "keywords": ["tangenti"]
    }
  ]
}
```

### GET /api/news/predict
Predict corruption index from news sentiment
```bash
curl "http://localhost:9001/api/news/predict?codice_fiscale_sa=XX123"
```

**Response:**
```json
{
  "codice_fiscale_sa": "XX123",
  "predicted_ci": 0.62,
  "confidence": 0.78,
  "drivers": {
    "sentiment_impact": -0.34,
    "keyword_frequency_impact": 0.12,
    "tone_volatility_impact": 0.15
  },
  "interpretation": "HIGH CORRUPTION RISK - Strong negative signals",
  "warning": "High negative sentiment detected"
}
```

## Architecture

```
┌─────────────────────────────────────────┐
│  PA Monitor Frontend (Angular, port 4217)
└────────────┬────────────────────────────┘
             │
         ┌───▼──────────────────────────┐
         │  Spring Boot Proxy (port 8082)
         └───┬──────────────────────────┘
             │
    ┌────────┼────────┬──────────┐
    │        │        │          │
┌───▼───┐ ┌──▼────┐ ┌──▼────┐ ┌──▼──────────────────┐
│ Elysia│ │ GDELT │ │ Risk  │ │ GDELT News Analyzer │
│(9000)│ │ API   │ │Module │ │ (THIS SERVICE, 9001)│
└───────┘ │(free) │ │Elysia │ ├──────────────────────┤
          └───────┘ │       │ │ • Sentiment Analysis │
                    └───────┘ │ • ML Predictions     │
                              │ • DuckDB Storage     │
                              └──────────────────────┘
```

## Installation & Deployment

### Docker Compose

Add to `docker-compose-dev.yml`:

```yaml
gdelt-news-analyzer:
  build:
    context: ./gdelt-news-analyzer
    dockerfile: Dockerfile
  ports:
    - "9001:9001"
  environment:
    - LOG_LEVEL=INFO
    - GDELT_TIMEOUT=30
  volumes:
    - ./gdelt-news-analyzer/data:/app/data
  depends_on:
    - document-manager-ms
  networks:
    - anac-network
  healthcheck:
    test: ["CMD", "curl", "-f", "http://localhost:9001/api/news/health"]
    interval: 30s
    timeout: 10s
    retries: 3
```

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run development server
python -m uvicorn main:app --reload --port 9001

# API docs will be at http://localhost:9001/docs
```

## Database Schema

### news_sentiment table
```sql
CREATE TABLE news_sentiment (
    id VARCHAR PRIMARY KEY,
    codice_fiscale_sa VARCHAR,
    article_date DATE,
    title VARCHAR,
    url VARCHAR,
    source_domain VARCHAR,
    source_country VARCHAR,
    tone FLOAT,              -- -100 to +100
    themes VARCHAR[],        -- ["CORRUPTION", ...]
    keywords VARCHAR[],      -- ["tangenti", ...]
    coverage_pct FLOAT,
    language VARCHAR,
    created_at TIMESTAMP
);
```

### news_predictions table
```sql
CREATE TABLE news_predictions (
    id VARCHAR PRIMARY KEY,
    codice_fiscale_sa VARCHAR,
    prediction_date DATE,
    predicted_ci FLOAT,      -- 0.0-1.0
    confidence FLOAT,        -- 0.0-1.0
    drivers JSON,            -- Feature importance
    interpretation VARCHAR,
    warning VARCHAR,
    model_version VARCHAR,
    created_at TIMESTAMP
);
```

## ML Model Details

**Algorithm**: Ridge Regression (scikit-learn)

**Features:**
1. `sentiment_score` - Average GDELT tone (-100 to +100)
2. `keyword_frequency` - Count of corruption-related terms
3. `tone_volatility` - Standard deviation of tone over period
4. `coverage_change` - Rate of change in article volume
5. `historical_correlation` - Historical sentiment-vs-actual-CI correlation

**Output**: Predicted Corruption Index (0.0-1.0)

**Confidence**: R² score of model training

## Training the Model

```python
# In production, this would be scheduled daily
from app.services.ml_predictor import CorruptionPredictor
from app.services.duckdb_store import NewsStore

predictor = CorruptionPredictor()
store = NewsStore()

# Get historical data
sentiment_data = store.get_training_data()  # From DB
actual_ci_data = fetch_actual_ci()  # From ANAC API

# Train
result = predictor.train(sentiment_data, actual_ci_data)
print(f"R² Score: {result['r2_score']}")
```

## Integration with Spring Boot Proxy

The proxy at port 8082 should forward requests to this service:

```java
@GetMapping("/api/news/timeline")
public ResponseEntity<?> newsTimeline(@RequestParam String cocice_fiscale_sa) {
    return proxyRequest("http://gdelt-news-analyzer:9001/api/news/timeline?codice_fiscale_sa=" + codice_fiscale_sa);
}
```

## Performance Considerations

- **GDELT API Rate**: ~100 articles per query, 3-month rolling window
- **Processing Time**: ~2-5 seconds per PA (including GDELT API call)
- **Storage**: ~100MB per 1M articles
- **Sentiment Analysis**: TextBlob (fast, ~0.1s per article)
- **ML Prediction**: Ridge Regression (<1ms)

## Future Enhancements

- [ ] Real-time model retraining (daily)
- [ ] Multi-language support for keywords
- [ ] Advanced NLP (spaCy, transformer models)
- [ ] Temporal MA analysis
- [ ] Alert system for high-risk spikes
- [ ] Explainability dashboards (SHAP)

## License

Same as PA Monitor project

## Support

For issues or questions, contact the development team.
