"""API routes for news intelligence endpoints - DATA VISUALIZATION ONLY (NO PERSISTENCE)"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional, List
from loguru import logger
from app.models.schemas import (
    TimelineResponse, SentimentResponse, ArticlesResponse, 
    PredictionResponse, ArticleInfo
)
from app.services import GDELTClient, SentimentAnalyzer, CorruptionPredictor
from datetime import datetime
import asyncio

router = APIRouter(prefix="/api/news", tags=["news"])

# Initialize services (NO DATABASE)
gdelt_client = GDELTClient()
sentiment_analyzer = SentimentAnalyzer()
ml_predictor = CorruptionPredictor()

# NOTE: Database (news_store) intentionally NOT initialized
# Data is fetched, processed in memory, and visualized only
# No persistent storage to DuckDB

@router.get("/timeline", response_model=TimelineResponse)
async def get_news_timeline(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    timespan: str = Query("90d", description="Time period (e.g., '90d', '1m', '3m')"),
    keywords: Optional[List[str]] = Query(None, description="Custom keywords to search")
):
    """
    Get news coverage timeline for selected PA
    Shows volume of coverage over time
    
    NOTE: Data is fetched from GDELT and NOT persisted to database
    """
    try:
        logger.info(f"Timeline request for PA: {codice_fiscale_sa} (NO PERSISTENCE)")
        
        # Get PA name (in production would come from PA registry DB)
        pa_name = codice_fiscale_sa  # Placeholder
        
        # Query GDELT API directly
        timeline_result = await gdelt_client.search_timeline(pa_name, timespan)
        
        if not timeline_result.get("success"):
            logger.warning(f"GDELT API returned no results for {pa_name}")
            # Return empty timeline
            return TimelineResponse(
                codice_fiscale_sa=codice_fiscale_sa,
                timespan=timespan,
                dates=[],
                coverage_volume=[],
                articles_count=[],
                avg_tone_per_day=[]
            )
        
        # Build response from GDELT result (in-memory only)
        articles = timeline_result.get("articles", [])
        
        if not articles:
            return TimelineResponse(
                codice_fiscale_sa=codice_fiscale_sa,
                timespan=timespan,
                dates=[],
                coverage_volume=[],
                articles_count=[],
                avg_tone_per_day=[]
            )
        
        # Group by date
        by_date = {}
        for article in articles:
            date_key = article.get("date", "")[:10]  # YYYY-MM-DD
            if date_key not in by_date:
                by_date[date_key] = {"count": 0, "tones": []}
            by_date[date_key]["count"] += 1
            if "tone" in article:
                by_date[date_key]["tones"].append(article["tone"])
        
        dates = sorted(by_date.keys())
        max_count = max([by_date[d]["count"] for d in dates]) if dates else 1
        
        return TimelineResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            timespan=timespan,
            dates=dates,
            coverage_volume=[(by_date[d]["count"] / max_count * 100) for d in dates],
            articles_count=[by_date[d]["count"] for d in dates],
            avg_tone_per_day=[
                sum(by_date[d]["tones"]) / len(by_date[d]["tones"]) if by_date[d]["tones"] else 0
                for d in dates
            ]
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Timeline error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/sentiment", response_model=SentimentResponse)
async def get_sentiment_analysis(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    timespan: str = Query("90d", description="Time period")
):
    """
    Get sentiment analysis and risk themes for PA
    Returns tone distribution, top keywords, and trends
    
    NOTE: Data is fetched from GDELT and NOT persisted to database
    """
    try:
        logger.info(f"Sentiment analysis for PA: {codice_fiscale_sa} (NO PERSISTENCE)")
        
        pa_name = codice_fiscale_sa
        
        # Query GDELT API directly
        articles_result = await gdelt_client.search_articles(pa_name, timespan)
        
        if not articles_result.get("success"):
            articles = []
        else:
            articles = articles_result.get("articles", [])
        
        if not articles:
            return SentimentResponse(
                codice_fiscale_sa=codice_fiscale_sa,
                avg_tone=0,
                tone_distribution={},
                top_themes=[],
                top_keywords=[],
                coverage_trend="stable",
                total_articles=0,
                analysis_period=timespan
            )
        
        # Analyze sentiment (in-memory only)
        analyzed = sentiment_analyzer.analyze_batch([
            {
                "title": a.get("title", ""),
                "text": ""
            } for a in articles
        ])
        
        agg_sentiment = sentiment_analyzer.aggregate_sentiment(analyzed)
        
        # NOTE: NOT saving to database - data for visualization only
        # news_store.save_articles(codice_fiscale_sa, analyzed)  <-- DISABLED
        
        trend = sentiment_analyzer.get_coverage_trend(analyzed)
        
        return SentimentResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            avg_tone=agg_sentiment["avg_tone"],
            tone_distribution=agg_sentiment["tone_distribution"],
            top_themes=agg_sentiment["top_themes"],
            top_keywords=agg_sentiment["top_keywords"],
            coverage_trend=trend,
            total_articles=agg_sentiment["total_articles"],
            analysis_period=timespan
        )
    
    except Exception as e:
        logger.error(f"Sentiment error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/articles", response_model=ArticlesResponse)
async def get_articles(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    limit: int = Query(10, ge=1, le=100, description="Max articles to return"),
    days: int = Query(90, ge=1, le=365, description="Look back period in days")
):
    """
    Get recent articles mentioning selected PA with risk keywords
    Returns most relevant articles with their sentiment
    
    NOTE: Data is fetched from GDELT and NOT persisted to database
    """
    try:
        logger.info(f"Articles query for PA: {codice_fiscale_sa}, limit: {limit} (NO PERSISTENCE)")
        
        timespan = f"{days}d"
        
        # Query GDELT API directly
        articles_result = await gdelt_client.search_articles(codice_fiscale_sa, timespan)
        
        if not articles_result.get("success"):
            articles_raw = []
        else:
            articles_raw = articles_result.get("articles", [])
        
        # NOTE: NOT loading from database - fetch fresh from GDELT
        # articles = news_store.get_recent_articles(codice_fiscale_sa, days)[:limit]  <-- DISABLED
        
        # Analyze sentiment for these articles (in-memory only)
        analyzed = sentiment_analyzer.analyze_batch([
            {
                "title": a.get("title", ""),
                "text": ""
            } for a in articles_raw[:limit]
        ])
        
        # Convert to response format
        article_list = [
            ArticleInfo(
                url=a.get("url", ""),
                title=a.get("title", ""),
                date=a.get("date", datetime.now().isoformat()),
                source_domain=a.get("source_domain", ""),
                source_country=a.get("source_country", ""),
                tone=a.get("tone", 0),
                language=a.get("language", "it"),
                themes=a.get("themes", []),
                keywords=a.get("keywords", [])
            ) for a in analyzed[:limit]
        ]
        
        return ArticlesResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            articles=article_list,
            total_found=len(article_list),
            period=f"{days}d"
        )
    
    except Exception as e:
        logger.error(f"Articles error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/predict", response_model=PredictionResponse)
async def predict_corruption_index(
    codice_fiscale_sa: str = Query(..., description="PA fiscal code"),
    days: int = Query(90, ge=7, le=365, description="Analysis period in days")
):
    """
    Predict corruption index for PA based on news sentiment
    Uses ML model trained on historical awards data + sentiment
    
    NOTE: Data is processed in-memory and NOT persisted to database
    """
    try:
        logger.info(f"Prediction request for PA: {codice_fiscale_sa} (NO PERSISTENCE)")
        
        timespan = f"{days}d"
        
        # Get articles from GDELT
        articles_result = await gdelt_client.search_articles(codice_fiscale_sa, timespan)
        
        if not articles_result.get("success"):
            articles = []
        else:
            articles = articles_result.get("articles", [])
        
        # NOTE: NOT reading from database statistics
        # stats = news_store.get_statistics(codice_fiscale_sa, days)  <-- DISABLED
        
        if not articles:
            logger.warning(f"No articles found for PA {codice_fiscale_sa}")
            raise HTTPException(status_code=404, detail="No articles found for this PA")
        
        # Calculate sentiment in-memory
        analyzed = sentiment_analyzer.analyze_batch([
            {
                "title": a.get("title", ""),
                "text": ""
            } for a in articles
        ])
        
        agg_sentiment = sentiment_analyzer.aggregate_sentiment(analyzed)
        
        # Prepare features for prediction
        sentiment_features = {
            "sentiment_score": agg_sentiment["avg_tone"],
            "keyword_frequency": agg_sentiment["total_articles"],
            "tone_volatility": 0.5,  # Placeholder
            "coverage_change": 0.0,   # Would need historical comparison
            "historical_correlation": 0.5  # Default correlation
        }
        
        # Make prediction
        prediction = ml_predictor.predict(sentiment_features)
        
        if not prediction.get("success"):
            raise HTTPException(status_code=500, detail="Prediction failed")
        
        # NOTE: NOT saving prediction to database
        # news_store.save_prediction(codice_fiscale_sa, prediction)  <-- DISABLED
        
        return PredictionResponse(
            codice_fiscale_sa=codice_fiscale_sa,
            predicted_ci=prediction["predicted_ci"],
            confidence=prediction["confidence"],
            drivers=prediction["drivers"],
            interpretation=prediction["interpretation"],
            warning=prediction["warning"],
            model_version=prediction["model_version"],
            last_updated=datetime.now()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "gdelt-news-analyzer",
        "persistence": "disabled - data visualization only",
        "ml_model": "trained" if ml_predictor.is_trained else "untrained"
    }
