"""FastAPI application entry point"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
import sys
from app.config import LOG_LEVEL, LOG_FORMAT
from app.routes import news

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format=LOG_FORMAT,
    level=LOG_LEVEL
)

# Create FastAPI app
app = FastAPI(
    title="GDELT News Analyzer",
    description="News intelligence and corruption prediction service based on GDELT API",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include route blueprints
app.include_router(news.router)

# Root endpoint
@app.get("/")
async def root():
    """API documentation"""
    return {
        "service": "GDELT News Analyzer",
        "version": "1.0.0",
        "description": "News intelligence and corruption prediction for Italian PAs",
        "endpoints": {
            "timeline": "GET /api/news/timeline?codice_fiscale_sa=XX123",
            "sentiment": "GET /api/news/sentiment?codice_fiscale_sa=XX123",
            "articles": "GET /api/news/articles?codice_fiscale_sa=XX123",
            "predict": "GET /api/news/predict?codice_fiscale_sa=XX123",
            "health": "GET /api/news/health"
        },
        "docs": "/docs",
        "openapi": "/openapi.json"
    }

# Startup event
@app.on_event("startup")
async def startup_event():
    logger.info("GDELT News Analyzer starting up")
    logger.info("Available endpoints:")
    logger.info("  - GET /api/news/timeline - Coverage volume over time")
    logger.info("  - GET /api/news/sentiment - Tone distribution and themes")
    logger.info("  - GET /api/news/articles - Recent articles feed")
    logger.info("  - GET /api/news/predict - Corruption index prediction")
    logger.info("  - GET /api/news/health - Health check")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    logger.info("GDELT News Analyzer shutting down")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=9001,
        reload=True,
        log_level="info"
    )
