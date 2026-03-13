# Integration Guide: GDELT News Analyzer with PA Monitor

## Overview

The GDELT News Analyzer microservice provides news intelligence and corruption index prediction for Italian Public Administrations. This document explains how to integrate it with PA Monitor frontend and backend.

## Architecture

```
┌─────────────────────────────────────┐
│  PA Monitor Frontend (Angular)       │
│  - Risk Indicators Component        │
│  - New: Media Intelligence Tab       │
└────────────┬────────────────────────┘
             │
             ▼
┌─────────────────────────────────────┐
│  Spring Boot Proxy (port 8082)       │
│  - Forwards to Elysia (9000)         │
│  - Forwards to GDELT Service (9001)  │
└────────┬──────────────┬──────────────┘
         │              │
         ▼              ▼
    ┌─────────┐   ┌──────────────────────┐
    │ Elysia  │   │ GDELT News Analyzer  │
    │(9000)   │   │ (9001) - THIS        │
    │Awards   │   │ News + Predictions   │
    │Risk Data│   └──────────────────────┘
    └─────────┘        │
                       ├─► DuckDB
                       └─► GDELT API
```

## 1. Frontend Integration (Angular)

### Create New Component: MediaIntelligence

**File:** `document-manager-mf/src/app/components/media-intelligence/media-intelligence.component.ts`

```typescript
import { Component, OnInit, OnDestroy } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { AdministrationStateService } from '../../services/administration-state.service';
import { Subscription } from 'rxjs';

interface TimelineData {
  dates: string[];
  coverage_volume: number[];
  articles_count: number[];
}

interface SentimentData {
  avg_tone: number;
  tone_distribution: Record<string, number>;
  top_themes: string[];
  top_keywords: string[];
  coverage_trend: string;
}

interface PredictionData {
  predicted_ci: number;
  confidence: number;
  drivers: Record<string, number>;
  interpretation: string;
  warning?: string;
}

@Component({
  selector: 'dm-media-intelligence',
  templateUrl: './media-intelligence.component.html',
  styleUrls: ['./media-intelligence.component.css']
})
export class MediaIntelligenceComponent implements OnInit, OnDestroy {
  
  selectedAdministrationName: string = '';
  selectedAdministrationCf: string | null = null;
  
  timelineData: TimelineData | null = null;
  sentimentData: SentimentData | null = null;
  predictionData: PredictionData | null = null;
  articles: any[] = [];
  
  loading: boolean = false;
  error: string | null = null;
  
  private subs: Subscription[] = [];
  private apiBase = '/api/news';  // Proxied through Spring Boot
  
  constructor(
    private http: HttpClient,
    private administrationStateService: AdministrationStateService
  ) {}
  
  ngOnInit(): void {
    const adminSub = this.administrationStateService.selectedAdministration$.subscribe(pa => {
      this.selectedAdministrationName = pa?.name || '';
      this.selectedAdministrationCf = pa?.cf || null;
      
      if (this.selectedAdministrationCf) {
        this.loadMediaIntelligence();
      }
    });
    this.subs.push(adminSub);
  }
  
  ngOnDestroy(): void {
    this.subs.forEach(s => s.unsubscribe());
  }
  
  loadMediaIntelligence(): void {
    if (!this.selectedAdministrationCf) return;
    
    this.loading = true;
    this.error = null;
    
    // Parallel requests for all data
    Promise.all([
      this.loadTimeline(),
      this.loadSentiment(),
      this.loadArticles(),
      this.loadPrediction()
    ]).catch(err => {
      this.error = 'Failed to load media intelligence data';
      console.error(err);
    }).finally(() => {
      this.loading = false;
    });
  }
  
  private loadTimeline(): Promise<void> {
    return this.http.get<any>(
      `${this.apiBase}/timeline?codice_fiscale_sa=${this.selectedAdministrationCf}`
    ).toPromise().then(data => {
      this.timelineData = data;
    });
  }
  
  private loadSentiment(): Promise<void> {
    return this.http.get<any>(
      `${this.apiBase}/sentiment?codice_fiscale_sa=${this.selectedAdministrationCf}`
    ).toPromise().then(data => {
      this.sentimentData = data;
    });
  }
  
  private loadArticles(): Promise<void> {
    return this.http.get<any>(
      `${this.apiBase}/articles?codice_fiscale_sa=${this.selectedAdministrationCf}&limit=10`
    ).toPromise().then(data => {
      this.articles = data.articles || [];
    });
  }
  
  private loadPrediction(): Promise<void> {
    return this.http.get<any>(
      `${this.apiBase}/predict?codice_fiscale_sa=${this.selectedAdministrationCf}`
    ).toPromise().then(data => {
      this.predictionData = data;
    });
  }
}
```

### Add to Risk Indicators Component

In the risk-indicators component template, add a new tab/section:

```html
<mat-tab-group>
  <!-- Existing tabs -->
  <mat-tab label="📊 Indicatori">...</mat-tab>
  <mat-tab label="📈 Appalti">...</mat-tab>
  
  <!-- NEW TAB -->
  <mat-tab label="📰 Media Intelligence">
    <dm-media-intelligence></dm-media-intelligence>
  </mat-tab>
</mat-tab-group>
```

## 2. Backend Integration (Spring Boot)

### Update TransparencyProxyController

**File:** `document-manager-ms/src/main/java/it/anticorruzione/dev/documentmanager/controller/TransparencyProxyController.java`

```java
@RequestMapping("/api/news")
@RestController
public class NewsProxyController {

    private static final String NEWS_API_URL = "http://gdelt-news-analyzer:9001/api/news";

    @GetMapping("/timeline")
    public ResponseEntity<?> newsTimeline(
            @RequestParam String codice_fiscale_sa,
            @RequestParam(defaultValue = "90d") String timespan) {
        
        return proxyRequest(
            String.format("%s/timeline?codice_fiscale_sa=%s&timespan=%s",
                NEWS_API_URL, codice_fiscale_sa, timespan)
        );
    }

    @GetMapping("/sentiment")
    public ResponseEntity<?> newsSentiment(
            @RequestParam String codice_fiscale_sa,
            @RequestParam(defaultValue = "90d") String timespan) {
        
        return proxyRequest(
            String.format("%s/sentiment?codice_fiscale_sa=%s&timespan=%s",
                NEWS_API_URL, codice_fiscale_sa, timespan)
        );
    }

    @GetMapping("/articles")
    public ResponseEntity<?> newsArticles(
            @RequestParam String codice_fiscale_sa,
            @RequestParam(defaultValue = "10") int limit,
            @RequestParam(defaultValue = "90") int days) {
        
        return proxyRequest(
            String.format("%s/articles?codice_fiscale_sa=%s&limit=%d&days=%d",
                NEWS_API_URL, codice_fiscale_sa, limit, days)
        );
    }

    @GetMapping("/predict")
    public ResponseEntity<?> predictCorruptionIndex(
            @RequestParam String codice_fiscale_sa,
            @RequestParam(defaultValue = "90") int days) {
        
        return proxyRequest(
            String.format("%s/predict?codice_fiscale_sa=%s&days=%d",
                NEWS_API_URL, codice_fiscale_sa, days)
        );
    }

    @GetMapping("/health")
    public ResponseEntity<?> newsHealth() {
        return proxyRequest(NEWS_API_URL + "/health");
    }

    private ResponseEntity<?> proxyRequest(String url) {
        try {
            RestTemplate restTemplate = new RestTemplate();
            ResponseEntity<Object> response = restTemplate.getForEntity(url, Object.class);
            return response;
        } catch (Exception e) {
            return ResponseEntity.status(503).body(
                Map.of("error", "News API unavailable", "details", e.getMessage())
            );
        }
    }
}
```

## 3. Docker Compose Configuration

Already added to `docker-compose-dev.yml`:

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
```

## 4. Deployment Steps

### Step 1: Build GDELT Service

```bash
cd /Users/giovanniolive/Progetti/Base-anac-dev
docker-compose -f docker-compose-dev.yml build gdelt-news-analyzer
```

### Step 2: Start All Services

```bash
docker-compose -f docker-compose-dev.yml up -d
```

### Step 3: Verify Health

```bash
# Check GDELT service
curl http://localhost:9001/api/news/health

# Check proxy forwarding
curl http://localhost:8082/api/news/health
```

## 5. Frontend Tab/Component Setup

### Create Media Intelligence Tab

Save this as `media-intelligence.component.html`:

```html
<div class="media-intelligence-container">
  <div class="header">
    <h2>📰 Media Intelligence</h2>
    <span *ngIf="selectedAdministrationName" class="pa-name">
      {{ selectedAdministrationName }}
    </span>
  </div>

  <div *ngIf="loading" class="loading">
    <p><i class="fas fa-spinner fa-spin"></i> Loading news data...</p>
  </div>

  <div *ngIf="error" class="error">
    <p><i class="fas fa-exclamation-triangle"></i> {{ error }}</p>
  </div>

  <div *ngIf="!loading && !error" class="content">
    
    <!-- Timeline Section -->
    <div class="section" *ngIf="timelineData">
      <h3>📈 News Coverage Timeline (90 days)</h3>
      <p class="description">Volume of news coverage over time - shows media attention on this PA</p>
      <canvas id="timelineChart"></canvas>
    </div>

    <!-- Sentiment Distribution -->
    <div class="section" *ngIf="sentimentData">
      <h3>😊😔 Sentiment Distribution</h3>
      <div class="grid">
        <div class="tone-bar" *ngFor="let item of sentimentData.tone_distribution | keyvalue">
          <label>{{ item.key }}</label>
          <div class="bar">
            <div class="fill" [style.width.%]="(item.value / sentimentData | json) * 100"></div>
          </div>
          <span>{{ item.value }}</span>
        </div>
      </div>
    </div>

    <!-- Top Keywords & Themes -->
    <div class="section" *ngIf="sentimentData">
      <h3>🔤 Risk Keywords & Themes</h3>
      <div class="keywords">
        <span class="theme" *ngFor="let theme of sentimentData.top_themes">
          <i class="fas fa-tag"></i> {{ theme }}
        </span>
      </div>
      <div class="keywords">
        <span class="keyword" *ngFor="let keyword of sentimentData.top_keywords">
          {{ keyword }}
        </span>
      </div>
    </div>

    <!-- Prediction Card -->
    <div class="section prediction" *ngIf="predictionData">
      <h3>🎯 Predicted Corruption Index (from News)</h3>
      <div class="prediction-card">
        <div class="ci-meter">
          <div class="ci-value" [ngClass]="predictionData.predicted_ci > 0.6 ? 'high' : 'low'">
            {{ (predictionData.predicted_ci * 100).toFixed(1) }}%
          </div>
          <div class="ci-label">Predicted CI</div>
        </div>
        <div class="prediction-details">
          <p class="interpretation">{{ predictionData.interpretation }}</p>
          <p class="warning" *ngIf="predictionData.warning">
            <i class="fas fa-warning"></i> {{ predictionData.warning }}
          </p>
          <p class="confidence">Model Confidence: {{ (predictionData.confidence * 100).toFixed(1) }}%</p>
        </div>
      </div>
    </div>

    <!-- Articles Feed -->
    <div class="section articles" *ngIf="articles.length > 0">
      <h3>📃 Recent Articles (Risk Keywords)</h3>
      <div class="article" *ngFor="let article of articles">
        <div class="article-header">
          <a [href]="article.url" target="_blank" class="title">{{ article.title }}</a>
          <span class="tone" [ngClass]="article.tone < -10 ? 'negative' : 'neutral'">
            Tone: {{ article.tone.toFixed(1) }}
          </span>
        </div>
        <div class="article-meta">
          <span class="source">{{ article.source_domain }}</span>
          <span class="date">{{ article.date | date:'short' }}</span>
        </div>
        <div class="article-keywords">
          <span class="keyword" *ngFor="let kw of article.keywords">{{ kw }}</span>
        </div>
      </div>
    </div>

  </div>
</div>
```

### Styles (media-intelligence.component.css)

```css
.media-intelligence-container {
  padding: 20px;
  background: #f5f5f5;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  border-bottom: 2px solid #1a73e8;
  padding-bottom: 10px;
}

.header h2 {
  margin: 0;
  color: #1a73e8;
}

.pa-name {
  background: #e8f0fe;
  padding: 8px 16px;
  border-radius: 20px;
  font-weight: 600;
}

.section {
  background: white;
  padding: 20px;
  margin-bottom: 15px;
  border-radius: 8px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.section h3 {
  margin-top: 0;
  color: #333;
  display: flex;
  align-items: center;
  gap: 10px;
}

.description {
  font-size: 0.9rem;
  color: #666;
  margin-bottom: 15px;
  font-style: italic;
}

.prediction-card {
  display: flex;
  gap: 20px;
  align-items: center;
}

.ci-meter {
  text-align: center;
  min-width: 120px;
}

.ci-value {
  font-size: 2.5rem;
  font-weight: bold;
  padding: 20px;
  border-radius: 50%;
  width: 120px;
  height: 120px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f0f0;
}

.ci-value.high {
  background: #ffebee;
  color: #d32f2f;
}

.ci-value.low {
  background: #e8f5e9;
  color: #388e3c;
}

.keywords {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 10px;
}

.keyword, .theme {
  background: #e3f2fd;
  color: #1976d2;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 0.85rem;
}

.article {
  padding: 12px 0;
  border-bottom: 1px solid #eee;
}

.article:last-child {
  border-bottom: none;
}

.article-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.article .title {
  color: #1a73e8;
  text-decoration: none;
  font-weight: 500;
  flex: 1;
}

.article .title:hover {
  text-decoration: underline;
}

.tone {
  font-size: 0.9rem;
  padding: 4px 8px;
  border-radius: 4px;
}

.tone.negative {
  background: #ffebee;
  color: #d32f2f;
}

.tone.neutral {
  background: #f5f5f5;
  color: #666;
}

.article-meta {
  font-size: 0.85rem;
  color: #999;
  margin-bottom: 8px;
}

.source {
  margin-right: 15px;
}

.loading, .error {
  background: white;
  padding: 20px;
  text-align: center;
  border-radius: 8px;
}

.error {
  border-left: 4px solid #d32f2f;
  color: #d32f2f;
}
```

## 6. Testing

### Test API Directly

```bash
# Timeline
curl "http://localhost:9001/api/news/timeline?codice_fiscale_sa=80087270585"

# Sentiment
curl "http://localhost:9001/api/news/sentiment?codice_fiscale_sa=80087270585"

# Prediction
curl "http://localhost:9001/api/news/predict?codice_fiscale_sa=80087270585"

# Through proxy
curl "http://localhost:8082/api/news/predict?codice_fiscale_sa=80087270585"
```

### Via Browser

Navigate to:
- Frontend tab: `http://localhost:4217` → Media Intelligence tab
- API docs: `http://localhost:9001/docs`
- Proxy health: `http://localhost:8082/api/news/health`

## 7. Monitoring & Maintenance

### Check Service Status

```bash
docker ps | grep gdelt
docker logs gdelt-news-analyzer-dev -f --tail 50
```

### View Stored Data

```python
import duckdb

conn = duckdb.connect('gdelt-news-analyzer/data/news_analyzer.duckdb')
recent = conn.execute("""
  SELECT * FROM news_sentiment 
  WHERE codice_fiscale_sa = '80087270585'
  ORDER BY created_at DESC LIMIT 10
""").fetchall()
print(recent)
```

### Update Model

```bash
# Retrain model periodically
python gdelt-news-analyzer/scripts/train_model.py
```

## 8. Next Steps

- [ ] Create charts component for timeline visualization
- [ ] Add real-time WebSocket updates for live news
- [ ] Implement daily model retraining schedule
- [ ] Add alert system for high-risk spikes
- [ ] Create admin dashboard for model metrics
- [ ] Add export functionality (PDF, Excel)
