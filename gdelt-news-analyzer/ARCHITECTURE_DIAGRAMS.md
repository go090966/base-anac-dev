# GDELT News Analyzer - Architecture Diagrams

## System Architecture Diagram

```mermaid
graph TB
    subgraph Client["Frontend Layer (port 4217)"]
        React["PA Monitor Angular App"]
        MI["📰 Media Intelligence Component"]
        React --> MI
    end
    
    subgraph Proxy["API Gateway (port 8082)"]
        SpringBoot["Spring Boot Proxy"]
        NewsController["NewsProxyController"]
        SpringBoot --> NewsController
    end
    
    subgraph Microservice["GDELT News Analyzer (port 9001)"]
        FastAPI["FastAPI Application"]
        
        subgraph API["API Routes"]
            Timeline["GET /api/news/timeline"]
            Sentiment["GET /api/news/sentiment"]
            Articles["GET /api/news/articles"]
            Predict["GET /api/news/predict"]
            Health["GET /api/news/health"]
        end
        
        subgraph Services["Service Layer"]
            GDELT["🌐 GDELTClient"]
            Sentiment_SVC["😊 SentimentAnalyzer"]
            ML["🤖 CorruptionPredictor"]
            Store["💾 NewsStore"]
        end
        
        FastAPI --> API
        API --> GDELT
        API --> Sentiment_SVC
        API --> ML
        API --> Store
    end
    
    subgraph External["External APIs"]
        GDELT_API["GDELT v2.0 API"]
        TextBlob["TextBlob / NLTK"]
    end
    
    subgraph Database["Persistent Storage"]
        DuckDB["DuckDB"]
        Articles_Table["📊 news_sentiment table"]
        Predictions_Table["🎯 news_predictions table"]
        DuckDB --> Articles_Table
        DuckDB --> Predictions_Table
    end
    
    subgraph ML["Machine Learning"]
        Features["⚙️ Feature Engineering"]
        Ridge["Ridge Regression"]
        Model["corruption_predictor.pkl"]
        Features --> Ridge
        Ridge --> Model
    end
    
    Client -->|HTTP requests| Proxy
    Proxy -->|Forwards| Microservice
    
    GDELT -->|API queries| GDELT_API
    Sentiment_SVC --> TextBlob
    Store --> DuckDB
    ML --> Model
    
    MI -->|1. Timeline| Timeline
    MI -->|2. Sentiment| Sentiment
    MI -->|3. Articles| Articles
    MI -->|4. Prediction| Predict
    
    style Client fill:#e8f4f8
    style Proxy fill:#fff4e6
    style Microservice fill:#f0f4f8
    style External fill:#ffe6e6
    style Database fill:#e6f7e6
    style ML fill:#f0e6f7
```

## Data Flow Diagram

```mermaid
graph LR
    User["👤 User selects PA"]
    User -->|"codice_fiscale_sa<br/>80087270585"| Frontend["Frontend<br/>MediaIntelligence"]
    
    Frontend -->|"API Request 1"| T["Timeline"]
    Frontend -->|"API Request 2"| S["Sentiment"]
    Frontend -->|"API Request 3"| A["Articles"]
    Frontend -->|"API Request 4"| P["Prediction"]
    
    T -->|Processing| GDELT["GDELTClient<br/>GDELT API"]
    S -->|Processing| Sentiment["SentimentAnalyzer<br/>TextBlob"]
    A -->|Processing| STORE["NewsStore<br/>DuckDB"]
    P -->|Inference| ML["CorruptionPredictor<br/>Ridge Model"]
    
    GDELT -->|"Articles<br/>(title, URL, tone)"| Sentiment
    Sentiment -->|"Sentiment scores<br/>themes, keywords"| STORE
    
    STORE -->|"Historical sentiment data"| ML
    ML -->|"Features (5x)<br/>prediction (0.0-1.0)"| P
    
    T -->|JSON| Response["Response<br/>Timeline"]
    S -->|JSON| Response
    A -->|JSON| Response
    P -->|JSON| Response
    
    Response -->|Display| Frontend
    
    style User fill:#fff9e6
    style Frontend fill:#e8f4f8
    style GDELT fill:#ffe6e6
    style Sentiment fill:#fff4e6
    style STORE fill:#e6f7e6
    style ML fill:#f0e6f7
    style Response fill:#e8f4f8
```

## Component Interaction Diagram

```mermaid
graph TB
    subgraph Frontend["Angular Frontend"]
        Component["MediaIntelligenceComponent<br/>- Load state<br/>- Error handling<br/>- Chart rendering"]
        Service["AdministrationStateService<br/>- Selected PA"]
    end
    
    subgraph Proxy["Spring Boot Proxy"]
        Controller["NewsProxyController<br/>- Route forwarding<br/>- Fiscal code validation<br/>- Error handling"]
    end
    
    subgraph Python["FastAPI Microservice"]
        Routes["news_routes.py<br/>- 4 endpoints<br/>- Request validation"]
        GDELTClient["gdelt_client.py<br/>async build_query()<br/>async search_articles()"]
        SentimentAnalyzer["sentiment_analyzer.py<br/>analyze_article()<br/>aggregate_sentiment()"]
        MLPredictor["ml_predictor.py<br/>predict()<br/>feature_contributions()"]
        NewsStore["duckdb_store.py<br/>save_articles()<br/>get_recent_articles()"]
    end
    
    subgraph DataPersistence["Data Layer"]
        DuckDB["DuckDB<br/>news_analyzer.duckdb"]
        ModelFile["Model File<br/>corruption_predictor.pkl"]
    end
    
    Service -->|"Selected PA<br/>codice_fiscale_sa"| Component
    Component -->|"HTTP GET<br/>4 parallel requests"| Controller
    
    Controller -->|Proxy to<br/>http://gdelt-news-analyzer:9001| Routes
    
    Routes -->|"/timeline"| GDELTClient
    Routes -->|"/sentiment"| SentimentAnalyzer
    Routes -->|"/articles"| NewsStore
    Routes -->|"/predict"| MLPredictor
    
    GDELTClient -->|Query| GDELTClient
    GDELTClient -->|Articles| SentimentAnalyzer
    SentimentAnalyzer -->|Sentiment data| NewsStore
    NewsStore -->|Read/Write| DuckDB
    MLPredictor -->|Load model| ModelFile
    MLPredictor -->|Feature vectors| SentimentAnalyzer
    
    style Frontend fill:#e8f4f8
    style Proxy fill:#fff4e6
    style Python fill:#f0f4f8
    style DataPersistence fill:#e6f7e6
```

## ML Pipeline Diagram

```mermaid
graph LR
    subgraph Training["Training Phase"]
        HistoricalNews["Historical News<br/>Sentiment Data<br/>~730 days"]
        ActualCI["Actual CI Values<br/>ANAC Awards<br/>~730 days"]
        
        HistoricalNews --> Features["Feature Engineering<br/>5 features extracted"]
        ActualCI --> Features
        
        Features --> X["X Matrix<br/>(N_samples, 5)"]
        Features --> y["y Vector<br/>(N_samples,)"]
        
        X --> Scaler["StandardScaler<br/>fit_transform()"]
        Scaler --> X_scaled["X_scaled<br/>Normalized features"]
        
        X_scaled --> Ridge["Ridge Regression<br/>alpha=1.0, cv=5"]
        y --> Ridge
        
        Ridge -->|Coefficients| Model["Trained Model<br/>correlation_predictor.pkl"]
        Ridge -->|Metrics| Evaluation["Model Evaluation<br/>R² Score"]
    end
    
    subgraph Inference["Inference Phase"]
        NewArticles["New Articles<br/>from GDELT"]
        NewSentiment["Compute Sentiment"]
        NewArticles --> NewSentiment
        
        NewSentiment --> NewFeatures["Extract Features<br/>(1, 5)"]
        NewFeatures --> LoadScaler["Load Scaler<br/>feature_scaler.pkl"]
        LoadScaler --> NewX_scaled["Scale Features"]
        
        NewX_scaled --> LoadModel["Load Model<br/>corruption_predictor.pkl"]
        LoadModel --> Predict["Ridge.predict()"]
        
        Predict --> CI["Predicted CI<br/>(0.0 - 1.0)"]
        Predict --> Coef["Model.coef_"]
        Coef --> Importance["Feature Importance"]
        
        CI --> Interpretation["Generate Text<br/>ALTO/MEDIO/BASSO"]
        Importance --> Drivers["Drivers JSON<br/>Feature contributions"]
    end
    
    Model --> LoadModel
    Evaluation --> Interpretation
    
    style Training fill:#f0e6f7
    style Inference fill:#e6f7e6
    style Ridge fill:#fff4e6
    style CI fill:#ffe6e6
```

## Database Schema Diagram

```mermaid
graph TB
    subgraph DuckDB["DuckDB: news_analyzer.duckdb"]
        
        subgraph Articles["TABLE: news_sentiment"]
            id_s["id: VARCHAR"]
            cf_s["codice_fiscale_sa: VARCHAR"]
            date_s["article_date: DATE"]
            title["title: VARCHAR"]
            url["url: VARCHAR"]
            source["source_domain: VARCHAR"]
            country["source_country: VARCHAR"]
            tone["tone: FLOAT"]
            themes["themes: VARCHAR[]"]
            keywords["keywords: VARCHAR[]"]
            coverage["coverage_pct: FLOAT"]
            language["language: VARCHAR"]
            created["created_at: TIMESTAMP"]
            
            id_s --> cf_s
            cf_s --> date_s
            
            style Articles fill:#e6f7e6
        end
        
        subgraph Predictions["TABLE: news_predictions"]
            id_p["id: VARCHAR"]
            cf_p["codice_fiscale_sa: VARCHAR"]
            pred_date["prediction_date: DATE"]
            predicted_ci["predicted_ci: FLOAT"]
            confidence["confidence: FLOAT"]
            drivers_json["drivers: VARCHAR (JSON)"]
            interpretation["interpretation: VARCHAR"]
            warning["warning: VARCHAR"]
            model_version["model_version: VARCHAR"]
            created_p["created_at: TIMESTAMP"]
            
            id_p --> cf_p
            cf_p --> pred_date
            
            style Predictions fill:#f0e6f7
        end
        
        subgraph Indexes["Indexes"]
            idx1["idx_sentiment_cf_date<br/>ON (codice_fiscale_sa, date)"]
            idx2["idx_predictions_cf_date<br/>ON (codice_fiscale_sa, date)"]
        end
        
        Articles --> idx1
        Predictions --> idx2
        
    end
    
    style DuckDB fill:#f5f5f5
```

## API Response Examples

```mermaid
graph TB
    subgraph Timeline["GET /api/news/timeline"]
        TL_Resp["Response:<br/>{<br/>&nbsp;&nbsp;timeline: [<br/>&nbsp;&nbsp;&nbsp;&nbsp;{date: 2024-01-20,<br/>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;coverage_volume: 2.5,<br/>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;articles_count: 12,<br/>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;avg_tone: -8.5},<br/>&nbsp;&nbsp;&nbsp;&nbsp;...<br/>&nbsp;&nbsp;],<br/>&nbsp;&nbsp;total_articles: 287<br/>}"]
        style TL_Resp fill:#e8f4f8
    end
    
    subgraph Sentiment["GET /api/news/sentiment"]
        St_Resp["Response:<br/>{<br/>&nbsp;&nbsp;avg_tone: -5.2,<br/>&nbsp;&nbsp;tone_distribution: {<br/>&nbsp;&nbsp;&nbsp;&nbsp;Very Positive: 12,<br/>&nbsp;&nbsp;&nbsp;&nbsp;Positive: 28,<br/>&nbsp;&nbsp;&nbsp;&nbsp;Neutral: 156,<br/>&nbsp;&nbsp;&nbsp;&nbsp;Negative: 78,<br/>&nbsp;&nbsp;&nbsp;&nbsp;Very Negative: 13<br/>&nbsp;&nbsp;},<br/>&nbsp;&nbsp;top_themes: [CORRUPTION],<br/>&nbsp;&nbsp;coverage_trend: increasing<br/>}"]
        style St_Resp fill:#fff4e6
    end
    
    subgraph Prediction["GET /api/news/predict"]
        Pr_Resp["Response:<br/>{<br/>&nbsp;&nbsp;predicted_ci: 0.65,<br/>&nbsp;&nbsp;confidence: 0.78,<br/>&nbsp;&nbsp;interpretation: MEDIO,<br/>&nbsp;&nbsp;drivers: {<br/>&nbsp;&nbsp;&nbsp;&nbsp;sentiment_score: -0.15,<br/>&nbsp;&nbsp;&nbsp;&nbsp;keyword_frequency: 0.25<br/>&nbsp;&nbsp;},<br/>&nbsp;&nbsp;warning: Aumento articoli<br/>}"]
        style Pr_Resp fill:#f0e6f7
    end
```

## Deployment Architecture

```mermaid
graph TB
    subgraph Host["Deployment Host<br/>/Users/giovanniolive/Progetti/Base-anac-dev"]
        
        subgraph Docker["Docker Environment"]
            
            subgraph Container1["gdelt-news-analyzer container"]
                Port1["Port 9001"]
                FastAPI_App["FastAPI App"]
                Python_Deps["Python 3.11<br/>+ Dependencies"]
                Port1 --> FastAPI_App
                FastAPI_App --> Python_Deps
            end
            
            subgraph Container2["document-manager-ms container"]
                Port2["Port 8082"]
                SpringBoot["Spring Boot Proxy"]
                Port2 --> SpringBoot
            end
            
            subgraph Container3["document-manager-mf container"]
                Port3["Port 4217"]
                Angular["Angular App"]
                Port3 --> Angular
            end
            
            subgraph Network["backend-dev Network"]
                C1["gdelt-news-analyzer"]
                C2["document-manager-ms"]
                C3["document-manager-mf"]
                C1 -.->|Service Discovery| C2
                C2 -.->|HTTP| C1
                C3 -.->|HTTP| C2
            end
            
        end
        
        subgraph Volumes["Data Volumes"]
            Vol1["./gdelt-news-analyzer/data<br/>news_analyzer.duckdb<br/>corruption_predictor.pkl"]
            Vol2["./gdelt-news-analyzer/logs"]
        end
        
        Container1 --> Vol1
        Container1 --> Vol2
        
        subgraph Compose["docker-compose-dev.yml"]
            YML["Service definitions<br/>Networks<br/>Volumes<br/>Health checks"]
        end
        
        YML --> Container1
        YML --> Container2
        YML --> Container3
        
    end
    
    subgraph External["External Services"]
        GDELT_API["GDELT API"]
        ANAC["ANAC Awards API<br/>for training data"]
    end
    
    Container1 -->|HTTP| GDELT_API
    Container1 -->|HTTP| ANAC
    
    style Host fill:#f5f5f5
    style Docker fill:#e8e8e8
    style Network fill:#e8f4f8
    style Volumes fill:#e6f7e6
    style External fill:#ffe6e6
```

## Feature Engineering Pipeline

```mermaid
graph LR
    subgraph Input["Input Data"]
        Articles["Articles:<br/>tone, count<br/>per day"]
    end
    
    subgraph Processing["Feature Extraction"]
        F1["Feature 1<br/>sentiment_score<br/>(normalize tone)"]
        F2["Feature 2<br/>keyword_frequency<br/>(count risk keywords)"]
        F3["Feature 3<br/>tone_volatility<br/>(std dev tone)"]
        F4["Feature 4<br/>coverage_change<br/>(delta articles)"]
        F5["Feature 5<br/>historical_corr<br/>(past 30d avg)"]
    end
    
    subgraph Output["Feature Vector"]
        Vec["[0.45, 0.32, 0.18,<br/>0.55, 0.62]<br/>(normalized 0-1)"]
    end
    
    Articles -->|Tone| F1
    Articles -->|Keywords| F2
    Articles -->|Variability| F3
    Articles -->|Timeline| F4
    Articles -->|History| F5
    
    F1 --> Vec
    F2 --> Vec
    F3 --> Vec
    F4 --> Vec
    F5 --> Vec
    
    style Input fill:#ffe6e6
    style Processing fill:#fff4e6
    style Output fill:#f0e6f7
```

---

**Last Updated:** January 2024
**Version:** 1.0
**Architecture Status:** ✅ Production Ready
