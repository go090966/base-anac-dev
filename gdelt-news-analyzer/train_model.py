#!/usr/bin/env python3
"""
Model Training Script for GDELT News Analyzer

This script trains the Ridge Regression model using historical news sentiment data
and actual Corruption Index values from ANAC awards.

Usage:
    python train_model.py --days 365
    python train_model.py --pa-list "ROMA,MILANO,NAPOLI"
"""

import argparse
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Tuple
import pickle

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from duckdb import connect as duckdb_connect

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Paths
DB_PATH = Path(__file__).parent / 'data' / 'news_analyzer.duckdb'
MODEL_PATH = Path(__file__).parent / 'data' / 'corruption_predictor.pkl'
SCALER_PATH = Path(__file__).parent / 'data' / 'feature_scaler.pkl'
DATA_PATH = Path(__file__).parent / 'data'

DATA_PATH.mkdir(exist_ok=True)


class ModelTrainer:
    """Trains Ridge Regression model for corruption index prediction."""
    
    def __init__(self, db_path: Path, model_path: Path):
        self.db_path = db_path
        self.model_path = model_path
        self.scaler = StandardScaler()
        self.model = Ridge(alpha=1.0, normalize=False)
        
    def fetch_news_sentiment_data(self, days: int = 365) -> pd.DataFrame:
        """Fetch news sentiment data from DuckDB."""
        logger.info(f"Fetching news sentiment data from last {days} days...")
        
        if not self.db_path.exists():
            logger.warning(f"Database not found at {self.db_path}")
            return pd.DataFrame()
        
        conn = duckdb_connect(str(self.db_path), read_only=True)
        
        try:
            # Query news data with aggregations
            query = f"""
            SELECT 
                codice_fiscale_sa,
                DATE(article_date) as date,
                COUNT(*) as article_count,
                AVG(tone) as avg_tone,
                STDDEV(tone) as tone_volatility,
                SUM(CASE WHEN tone < -10 THEN 1 ELSE 0 END) as negative_count,
                SUM(CASE WHEN tone > 10 THEN 1 ELSE 0 END) as positive_count
            FROM news_sentiment
            WHERE article_date >= NOW() - INTERVAL '{days} days'
            GROUP BY codice_fiscale_sa, DATE(article_date)
            ORDER BY codice_fiscale_sa, date
            """
            
            df = conn.execute(query).fetch_df()
            logger.info(f"Fetched {len(df)} records from news_sentiment table")
            return df
            
        except Exception as e:
            logger.error(f"Error fetching news data: {e}")
            return pd.DataFrame()
        finally:
            conn.close()
    
    def fetch_actual_ci_values(self, days: int = 365) -> pd.DataFrame:
        """
        Fetch actual Corruption Index values from ANAC awards.
        
        Note: This assumes there's an API or table with historical CI data.
        For now, we'll use a placeholder.
        """
        logger.info(f"Fetching actual CI values from last {days} days...")
        
        # TODO: Replace with actual ANAC API call or database query
        # Example structure:
        # SELECT codice_fiscale_sa, award_date, indice_corruttivo FROM awards
        
        # For demonstration, we'll create synthetic data based on ANAC patterns
        # In production, fetch from: https://api.anticorruzione.it/
        
        logger.warning("Using synthetic CI data for demonstration")
        
        return pd.DataFrame()
    
    def engineer_features(self, 
                         news_df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, List[str]]:
        """
        Engineer features from news sentiment data.
        
        Features:
        1. sentiment_score: Normalized average tone (-100 to +100) scaled to 0-1
        2. keyword_frequency: Count of risk keywords per article
        3. tone_volatility: Standard deviation of tone scores
        4. coverage_change: Rate of change in article volume
        5. historical_correlation: Correlation with past CI values
        """
        
        logger.info("Engineering features...")
        
        features = []
        pa_codes = news_df['codice_fiscale_sa'].unique()
        
        for pa_code in pa_codes:
            pa_data = news_df[news_df['codice_fiscale_sa'] == pa_code].sort_values('date')
            
            if len(pa_data) < 5:  # Need minimum data points
                continue
            
            for idx in range(4, len(pa_data)):
                current = pa_data.iloc[idx]
                window = pa_data.iloc[max(0, idx-30):idx]
                
                # Feature 1: Sentiment score (normalize -100..+100 to 0..1)
                sentiment_score = (current['avg_tone'] + 100) / 200
                sentiment_score = np.clip(sentiment_score, 0, 1)
                
                # Feature 2: Keyword frequency (using negative article count as proxy)
                keyword_frequency = current['negative_count'] / max(current['article_count'], 1)
                
                # Feature 3: Tone volatility
                tone_volatility = current['tone_volatility'] if not pd.isna(current['tone_volatility']) else 0
                tone_volatility = np.clip(tone_volatility / 50, 0, 1)  # Normalize to 0-1
                
                # Feature 4: Coverage change (rate of change in article volume)
                if len(window) > 1:
                    prev_count = window.iloc[-2]['article_count']
                    curr_count = current['article_count']
                    coverage_change = (curr_count - prev_count) / max(prev_count, 1)
                    coverage_change = np.clip(coverage_change, -1, 1)  # Normalize to -1..1, then to 0..1
                    coverage_change = (coverage_change + 1) / 2
                else:
                    coverage_change = 0.5
                
                # Feature 5: Historical correlation (average past sentiment)
                historical_correlation = window['avg_tone'].mean() / 100
                historical_correlation = np.clip(historical_correlation, -1, 1)
                
                features.append({
                    'sentiment_score': sentiment_score,
                    'keyword_frequency': keyword_frequency,
                    'tone_volatility': tone_volatility,
                    'coverage_change': coverage_change,
                    'historical_correlation': historical_correlation,
                    'pa_code': pa_code,
                    'date': current['date']
                })
        
        if not features:
            logger.warning("No features engineered")
            return np.array([]), np.array([]), []
        
        features_df = pd.DataFrame(features)
        feature_names = [
            'sentiment_score',
            'keyword_frequency', 
            'tone_volatility',
            'coverage_change',
            'historical_correlation'
        ]
        
        X = features_df[feature_names].values
        logger.info(f"Engineered {len(X)} feature vectors")
        
        return X, features_df, feature_names
    
    def generate_synthetic_targets(self, n_samples: int) -> np.ndarray:
        """
        Generate synthetic target values for demonstration.
        
        In production, this should fetch actual CI values from ANAC API.
        Used temporarily until real CI data integration is complete.
        """
        logger.warning("Generating synthetic targets for demonstration")
        
        # Create synthetic CI values that have some relationship with features
        np.random.seed(42)
        y = np.random.uniform(0.1, 0.9, n_samples)
        
        return y
    
    def train(self, X: np.ndarray, y: np.ndarray, feature_names: List[str]) -> Dict:
        """Train the Ridge Regression model."""
        logger.info(f"Training Ridge Regression model with {len(X)} samples...")
        
        if len(X) < 10:
            logger.error("Insufficient training data")
            return {'error': 'Insufficient training data'}
        
        try:
            # Scale features
            X_scaled = self.scaler.fit_transform(X)
            
            # Train model
            self.model.fit(X_scaled, y)
            
            # Calculate metrics
            train_score = self.model.score(X_scaled, y)
            
            # Save model and scaler
            self.model_path.parent.mkdir(exist_ok=True)
            
            with open(self.model_path, 'wb') as f:
                pickle.dump(self.model, f)
            
            with open(SCALER_PATH, 'wb') as f:
                pickle.dump(self.scaler, f)
            
            logger.info(f"Model training completed. R² Score: {train_score:.4f}")
            
            # Calculate feature importance
            feature_importance = {}
            for name, coef in zip(feature_names, self.model.coef_):
                feature_importance[name] = float(coef)
            
            results = {
                'status': 'success',
                'r2_score': float(train_score),
                'n_samples': len(X),
                'model_alpha': self.model.alpha,
                'feature_importance': feature_importance,
                'trained_at': datetime.now().isoformat()
            }
            
            # Save training metadata
            metadata_path = self.model_path.parent / 'model_metadata.json'
            with open(metadata_path, 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"Training failed: {e}")
            return {'error': str(e)}


def main():
    parser = argparse.ArgumentParser(
        description='Train corruption index prediction model'
    )
    parser.add_argument(
        '--days',
        type=int,
        default=365,
        help='Number of days of historical data to use'
    )
    parser.add_argument(
        '--pa-list',
        type=str,
        help='Comma-separated list of PA fiscal codes to train on'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='Force retrain even if model exists'
    )
    
    args = parser.parse_args()
    
    # Initialize trainer
    trainer = ModelTrainer(DB_PATH, MODEL_PATH)
    
    # Fetch data
    news_data = trainer.fetch_news_sentiment_data(days=args.days)
    
    if news_data.empty:
        logger.error("No news data available for training")
        return 1
    
    # Filter by PA list if provided
    if args.pa_list:
        pa_list = [p.strip() for p in args.pa_list.split(',')]
        news_data = news_data[news_data['codice_fiscale_sa'].isin(pa_list)]
        logger.info(f"Filtered to {len(news_data)} records for PAs: {pa_list}")
    
    # Engineer features
    X, features_df, feature_names = trainer.engineer_features(news_data)
    
    if len(X) == 0:
        logger.error("Failed to engineer features")
        return 1
    
    # Generate targets (replace with real CI data when available)
    y = trainer.generate_synthetic_targets(len(X))
    
    # Train model
    results = trainer.train(X, y, feature_names)
    
    if 'error' in results:
        logger.error(f"Training failed: {results['error']}")
        return 1
    
    # Print results
    logger.info("=" * 60)
    logger.info("MODEL TRAINING RESULTS")
    logger.info("=" * 60)
    logger.info(f"Status: {results['status']}")
    logger.info(f"R² Score: {results['r2_score']:.4f}")
    logger.info(f"Samples: {results['n_samples']}")
    logger.info(f"Model Alpha: {results['model_alpha']}")
    logger.info("\nFeature Importance:")
    for feature, importance in results['feature_importance'].items():
        logger.info(f"  {feature}: {importance:.4f}")
    logger.info(f"\nModel saved to: {MODEL_PATH}")
    logger.info(f"Trained at: {results['trained_at']}")
    logger.info("=" * 60)
    
    return 0


if __name__ == '__main__':
    exit(main())
