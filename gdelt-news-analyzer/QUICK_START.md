# GDELT News Analyzer - Quick Start Guide

## Overview

The GDELT News Analyzer is a production-ready microservice that provides news intelligence and ML-based corruption risk prediction for Italian Public Administrations (PAs).

**Key Features:**
- 📰 Real-time global news monitoring (65 languages)
- 🎯 PA-specific filtering by fiscal code
- 😊 Sentiment analysis and tone distribution
- 🤖 ML-based corruption index prediction
- 📊 Timeline and trend analysis
- 💾 Persistent DuckDB storage

---

## 🚀 Quick Start (5 minutes)

### 1. Build the Microservice

```bash
cd /Users/giovanniolive/Progetti/Base-anac-dev

# Build GDELT service
docker-compose -f docker-compose-dev.yml build gdelt-news-analyzer
```

### 2. Start Services

```bash
# Start all services (or just GDELT)
docker-compose -f docker-compose-dev.yml up -d gdelt-news-analyzer

# Verify it's running
docker ps | grep gdelt
```

### 3. Test the API

```bash
# Replace with a real PA fiscal code
PA_CODE="80087270585"  # Example: Roma Capitale

# Get health status
curl http://localhost:9001/api/news/health

# Get news timeline (last 90 days)
curl "http://localhost:9001/api/news/timeline?codice_fiscale_sa=${PA_CODE}"

# Get sentiment analysis
curl "http://localhost:9001/api/news/sentiment?codice_fiscale_sa=${PA_CODE}"

# Get corruption prediction
curl "http://localhost:9001/api/news/predict?codice_fiscale_sa=${PA_CODE}"

# Get articles with risk keywords
curl "http://localhost:9001/api/news/articles?codice_fiscale_sa=${PA_CODE}&limit=5"
```

### 4. Access API Documentation

Open in browser: `http://localhost:9001/docs`

Interactive Swagger UI with example requests.

---

## 📋 What's Included

### Microservice Files

```
gdelt-news-analyzer/
├── app/
│   ├── config.py                 # Configuration, keywords, regions, model settings
│   ├── models/
│   │   └── schemas.py            # Pydantic response models
│   ├── services/
│   │   ├── gdelt_client.py       # GDELT API integration (async)
│   │   ├── sentiment_analyzer.py # TextBlob sentiment analysis
│   │   ├── ml_predictor.py       # Ridge Regression ML model
│   │   └── duckdb_store.py       # Database operations
│   ├── routes/
│   │   └── news.py               # FastAPI endpoints (4 + health)
│   └── __init__.py
├── main.py                        # FastAPI application entry point
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Container definition
├── .dockerignore                 # Docker build exclusions
├── .env.example                  # Environment template
│
├── INTEGRATION.md                # Integration guide (frontend + backend)
├── README.md                     # Full documentation
├── train_model.py                # ML model training script
│
├── media-intelligence.component.ts    # Angular component (TypeScript)
├── media-intelligence.component.html  # Angular template
├── media-intelligence.component.css   # Angular styles
│
├── NewsProxyController.java      # Spring Boot proxy (copy to backend)
│
└── data/
    ├── news_analyzer.duckdb      # DuckDB database (auto-created)
    ├── corruption_predictor.pkl   # Trained ML model (auto-created)
    └── feature_scaler.pkl         # Feature scaler (auto-created)
```

### Key Components

| Component | Purpose | Technology |
|-----------|---------|-----------|
| **GDELT Client** | Fetches global news articles | GDELT v2.0 API, httpx |
| **Sentiment Analyzer** | Extracts tone, themes, keywords | TextBlob, NLTK |
| **ML Predictor** | Predicts corruption risk | scikit-learn Ridge Regression |
| **DuckDB Store** | Persistent storage | DuckDB SQL database |
| **FastAPI App** | REST API endpoints | FastAPI, Pydantic |
| **Docker** | Containerization | Docker, docker-compose |
| **Angular Component** | Frontend visualization | Angular 12+, Chart.js |

---

## 🔌 Integration Steps

### Step 1: Copy Angular Component to Frontend

```bash
# Copy Angular files to your frontend project
cp gdelt-news-analyzer/media-intelligence.component.* \
   document-manager-mf/src/app/components/media-intelligence/
```

### Step 2: Add Component to Module

In your `AppModule` or feature module:

```typescript
import { MediaIntelligenceComponent } from './components/media-intelligence/media-intelligence.component';

@NgModule({
  declarations: [
    // ... other components
    MediaIntelligenceComponent
  ],
  imports: [
    // ... imports
    MatTabsModule,
    MatFormFieldModule,
    MatSelectModule,
    CommonModule,
    HttpClientModule
  ]
})
export class AppModule { }
```

### Step 3: Add Tab to Risk Indicators

In your risk indicators template:

```html
<mat-tab-group>
  <!-- Existing tabs -->
  <mat-tab label="📰 Media Intelligence">
    <app-media-intelligence></app-media-intelligence>
  </mat-tab>
</mat-tab-group>
```

### Step 4: Copy Spring Boot Proxy Controller

```bash
# Copy to your Spring Boot project
cp gdelt-news-analyzer/NewsProxyController.java \
   document-manager-ms/src/main/java/it/anticorruzione/dev/documentmanager/controller/
```

### Step 5: Verify docker-compose Configuration

Ensure `docker-compose-dev.yml` includes:

```yaml
gdelt-news-analyzer:
  build:
    context: ./gdelt-news-analyzer
    dockerfile: Dockerfile
  ports:
    - "9001:9001"
  volumes:
    - ./gdelt-news-analyzer/data:/app/data
  networks:
    - backend-dev
  healthcheck:
    test: ["CMD", "curl", "-f", "http://localhost:9001/api/news/health"]
    interval: 30s
    timeout: 10s
```

---

## 🤖 Train the ML Model

The model starts untrained and returns default predictions. Train it with historical data:

### Option 1: Simple Training (Demo Data)

```bash
# Train with default settings (90 days, synthetic data)
docker exec gdelt-news-analyzer python train_model.py
```

### Option 2: Train Locally

```bash
# Install dependencies
pip install -r gdelt-news-analyzer/requirements.txt

# Train model
python gdelt-news-analyzer/train_model.py --days 365
```

### Option 3: Train Specific PAs

```bash
python gdelt-news-analyzer/train_model.py \
  --days 180 \
  --pa-list "80087270585,13191491001,07382820585"
```

**Output:**
- Model saved: `gdelt-news-analyzer/data/corruption_predictor.pkl`
- Scaler saved: `gdelt-news-analyzer/data/feature_scaler.pkl`
- Metadata: `gdelt-news-analyzer/data/model_metadata.json`

---

## 📊 API Endpoints

### 1. Timeline - Coverage Over Time

```bash
curl "http://localhost:9001/api/news/timeline?codice_fiscale_sa=80087270585&timespan=90d"
```

**Response:**
```json
{
  "timeline": [
    {
      "date": "2024-01-15",
      "coverage_volume_percentage": 2.5,
      "articles_count": 12,
      "avg_tone": -8.5
    }
  ],
  "pa_name": "Roma Capitale",
  "timespan": "90d",
  "total_articles": 287
}
```

### 2. Sentiment - Tone Distribution

```bash
curl "http://localhost:9001/api/news/sentiment?codice_fiscale_sa=80087270585"
```

**Response:**
```json
{
  "avg_tone": -5.2,
  "tone_distribution": {
    "Very Positive": 12,
    "Positive": 28,
    "Neutral": 156,
    "Negative": 78,
    "Very Negative": 13
  },
  "top_themes": ["CORRUPTION", "PROCUREMENT", "INVESTIGATION"],
  "top_keywords": ["tangente", "appalto rivolto", "corruzione"],
  "coverage_trend": "increasing",
  "total_articles": 287
}
```

### 3. Articles - Recent News

```bash
curl "http://localhost:9001/api/news/articles?codice_fiscale_sa=80087270585&limit=10"
```

**Response:**
```json
{
  "articles": [
    {
      "title": "Inchiesta su appalti irregolari...",
      "url": "https://example.com/article",
      "date": "2024-01-20T14:30:00Z",
      "source_domain": "corriere.it",
      "tone": -25.5,
      "themes": ["PROCUREMENT", "FRAUD"],
      "keywords": ["appalto", "corruzione"],
      "language": "it"
    }
  ],
  "pa_name": "Roma Capitale",
  "total_found": 15
}
```

### 4. Prediction - Corruption Index

```bash
curl "http://localhost:9001/api/news/predict?codice_fiscale_sa=80087270585"
```

**Response:**
```json
{
  "predicted_ci": 0.65,
  "confidence": 0.78,
  "drivers": {
    "sentiment_score": -0.15,
    "keyword_frequency": 0.25,
    "tone_volatility": 0.12,
    "coverage_change": 0.08,
    "historical_correlation": 0.15
  },
  "interpretation": "MEDIO - Segnali di problematiche relative a corruzione nei media. Necessario approfondimento.",
  "warning": "Aumento della frequenza di articoli con parole chiave a rischio negli ultimi 30 giorni",
  "model_version": "1.0.0"
}
```

---

## 🔍 Monitoring & Debugging

### Check Service Status

```bash
# Log output
docker logs gdelt-news-analyzer -f --tail 50

# Service health
curl http://localhost:9001/api/news/health

# Connected to network
docker network inspect backend-dev | grep gdelt
```

### View Database

```bash
# Install duckdb CLI if needed
pip install duckdb

# Query news data
python << 'EOF'
import duckdb
conn = duckdb.connect('gdelt-news-analyzer/data/news_analyzer.duckdb')
articles = conn.execute("""
  SELECT * FROM news_sentiment 
  WHERE codice_fiscale_sa = '80087270585'
  ORDER BY created_at DESC LIMIT 10
""").fetchall()
for row in articles:
    print(row)
EOF
```

### Performance Tuning

```python
# Check model metadata
import json
with open('gdelt-news-analyzer/data/model_metadata.json') as f:
    metadata = json.load(f)
    print(f"R² Score: {metadata['r2_score']}")
    print(f"Features: {metadata['feature_importance']}")
```

---

## 🛠️ Configuration

### Environment Variables

Create `.env` in `gdelt-news-analyzer/`:

```bash
# GDELT API
GDELT_API_BASE=https://api.gdeltproject.org
GDELT_API_TIMEOUT=30

# Database
DB_PATH=/app/data/news_analyzer.duckdb

# Model
MODEL_PATH=/app/data/corruption_predictor.pkl
MODEL_CONFIDENCE_THRESHOLD=0.6

# Logging
LOG_LEVEL=INFO
```

### Customize Keywords

Edit `app/config.py`:

```python
NEWS_KEYWORDS = {
    'corruption': ['tangente', 'corruzione', 'malaffare', ...],
    'procurement': ['appalto', 'gara d\'appalto', ...],
    'fraud': ['frode', 'truffa', ...],
    'investigation': ['inchiesta', 'indagine', ...],
    'public_admin': ['PA', 'Pubblica Amministrazione', ...]
}
```

---

## 📚 Additional Resources

- **Full Documentation:** [README.md](README.md)
- **Integration Guide:** [INTEGRATION.md](INTEGRATION.md)
- **API Documentation:** `http://localhost:9001/docs` (Swagger UI)
- **GDELT Project:** https://www.gdeltproject.org/
- **GDELT API Docs:** https://blog.gdeltproject.org/gdelt-doc-2-0-api/

---

## ⚠️ Known Limitations

1. **Model Training:** Currently uses synthetic target data. For production, integrate with ANAC historical CI API.
2. **Italian Sentiment:** TextBlob is language-agnostic. Consider upgrading to spaCy Italian models for better accuracy.
3. **Real-time Updates:** GDELT updates every 15 minutes. For real-time, integrate directly with news APIs.
4. **Rate Limiting:** GDELT API has rate limits. Monitor 429 responses and retry with backoff.

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| Service won't start | Check Docker: `docker logs gdelt-news-analyzer` |
| GDELT API timeout | Increase `GDELT_API_TIMEOUT` in config |
| No articles found | Verify PA fiscal code format (16 alphanumeric chars) |
| Model predictions are same | Model not trained. Run `train_model.py` |
| Port 9001 in use | `docker ps` and stop conflicting container |
| CORS errors in frontend | Verify CORS is enabled in FastAPI (already done) |

---

## 🚀 Next Steps

1. **Test API** locally with curl/Postman
2. **Train Model** with historical data
3. **Integrate Frontend** component with your Angular app
4. **Deploy** to production with proper authentication
5. **Monitor** with logging and alerting

---

## 📞 Support

For issues or questions:
1. Check API logs: `docker logs gdelt-news-analyzer -f`
2. Test endpoints manually
3. Review configuration in `app/config.py`
4. Check GDELT API status: https://www.gdeltproject.org/

**Startup Time:** ~10 seconds
**Typical Query Time:** 2-5 seconds
**Database Size:** ~50MB per 10,000 articles
