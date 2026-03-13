"""Machine Learning predictor for corruption index"""
import pickle
import numpy as np
from pathlib import Path
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from typing import Dict, Tuple, Optional
from loguru import logger
from datetime import datetime, timedelta
from app.config import MODEL_CONFIG, MODEL_PATH

class CorruptionPredictor:
    """ML model to predict corruption index from news sentiment"""
    
    def __init__(self):
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.model_version = "1.0.0"
        self.feature_names = [
            "sentiment_score",
            "keyword_frequency", 
            "tone_volatility",
            "coverage_change",
            "historical_correlation"
        ]
        self._load_model()
    
    def _load_model(self):
        """Load pre-trained model if available"""
        if MODEL_PATH.exists():
            try:
                with open(MODEL_PATH, 'rb') as f:
                    data = pickle.load(f)
                    self.model = data.get('model')
                    self.scaler = data.get('scaler', self.scaler)
                    self.is_trained = True
                    logger.info("ML model loaded successfully")
            except Exception as e:
                logger.warning(f"Failed to load model: {str(e)}")
                self.is_trained = False
        else:
            logger.info("No pre-trained model found, starting with untrained model")
    
    def train(
        self,
        sentiment_history: np.ndarray,
        actual_ci_history: np.ndarray
    ) -> Dict[str, float]:
        """
        Train the model on historical data
        
        sentiment_history: (n_samples, n_features)
        actual_ci_history: (n_samples,)
        """
        
        try:
            # Scale features
            X_scaled = self.scaler.fit_transform(sentiment_history)
            
            # Train Ridge regression
            self.model = Ridge(
                alpha=MODEL_CONFIG["alpha"],
                normalize=MODEL_CONFIG["normalize"]
            )
            self.model.fit(X_scaled, actual_ci_history)
            
            self.is_trained = True
            
            # Calculate R² score
            r2_score = self.model.score(X_scaled, actual_ci_history)
            
            # Save model
            self._save_model()
            
            logger.info(f"Model trained successfully. R² = {r2_score:.3f}")
            
            return {
                "success": True,
                "r2_score": float(r2_score),
                "samples": len(actual_ci_history)
            }
        
        except Exception as e:
            logger.error(f"Training error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def predict(
        self,
        sentiment_data: Dict
    ) -> Dict:
        """
        Predict corruption index from sentiment features
        
        sentiment_data should contain:
        {
            "avg_tone": float,
            "keyword_frequency": int,
            "tone_std": float,
            "coverage_change": float,
            "historical_ratio": float
        }
        """
        
        if not self.is_trained or self.model is None:
            logger.warning("Model not trained, returning default prediction")
            return self._untrained_prediction()
        
        try:
            # Extract features in correct order
            features = np.array([
                sentiment_data.get("sentiment_score", 0),
                sentiment_data.get("keyword_frequency", 0),
                sentiment_data.get("tone_volatility", 0),
                sentiment_data.get("coverage_change", 0),
                sentiment_data.get("historical_correlation", 0)
            ]).reshape(1, -1)
            
            # Scale features
            features_scaled = self.scaler.transform(features)
            
            # Make prediction
            predicted_ci = float(self.model.predict(features_scaled)[0])
            
            # Bound prediction to [0, 1]
            predicted_ci = np.clip(predicted_ci, 0.0, 1.0)
            
            # Get confidence (R² on training data)
            confidence = max(0.0, min(1.0, self.model.score(features_scaled, features_scaled)))
            
            # Get feature contributions (importances)
            drivers = self._get_feature_contributions(features_scaled)
            
            # Generate interpretation
            interpretation = self._interpret_prediction(predicted_ci, drivers, sentiment_data)
            
            # Generate warning if needed
            warning = self._generate_warning(predicted_ci, sentiment_data)
            
            return {
                "success": True,
                "predicted_ci": round(predicted_ci, 4),
                "confidence": round(confidence, 4),
                "drivers": drivers,
                "interpretation": interpretation,
                "warning": warning,
                "model_version": self.model_version
            }
        
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "predicted_ci": 0.5,
                "confidence": 0.0
            }
    
    def _get_feature_contributions(self, features: np.ndarray) -> Dict:
        """Calculate feature importance based on model coefficients"""
        
        if self.model is None or not hasattr(self.model, 'coef_'):
            return {
                "sentiment_impact": 0.0,
                "keyword_frequency_impact": 0.0,
                "tone_volatility_impact": 0.0,
                "coverage_change_impact": 0.0,
                "historical_correlation_impact": 0.0
            }
        
        coefs = self.model.coef_
        total_abs = np.sum(np.abs(coefs))
        
        if total_abs == 0:
            total_abs = 1
        
        return {
            "sentiment_impact": float(coefs[0] / total_abs) if len(coefs) > 0 else 0.0,
            "keyword_frequency_impact": float(coefs[1] / total_abs) if len(coefs) > 1 else 0.0,
            "tone_volatility_impact": float(coefs[2] / total_abs) if len(coefs) > 2 else 0.0,
            "coverage_change_impact": float(coefs[3] / total_abs) if len(coefs) > 3 else 0.0,
            "historical_correlation_impact": float(coefs[4] / total_abs) if len(coefs) > 4 else 0.0,
        }
    
    def _interpret_prediction(self, predicted_ci: float, drivers: Dict, sentiment_data: Dict) -> str:
        """Generate human-readable interpretation"""
        
        if predicted_ci > 0.7:
            base = "⚠️ HIGH CORRUPTION RISK - Strong negative signals in news coverage"
        elif predicted_ci > 0.4:
            base = "⚠️ MODERATE CORRUPTION RISK - Mixed signals with concerning trends"
        else:
            base = "✅ LOW CORRUPTION RISK - News coverage shows limited negative patterns"
        
        # Add driver info
        avg_sentiment = sentiment_data.get("sentiment_score", 0)
        if avg_sentiment < -30:
            base += " | Driven by very negative sentiment"
        
        keyword_freq = sentiment_data.get("keyword_frequency", 0)
        if keyword_freq > 10:
            base += " | Multiple corruption-related keywords detected"
        
        return base
    
    def _generate_warning(self, predicted_ci: float, sentiment_data: Dict) -> Optional[str]:
        """Generate warning messages if needed"""
        
        warnings = []
        
        # High risk warning
        if predicted_ci > 0.75:
            warnings.append("CRITICAL: Corruption index prediction exceeds 0.75")
        
        # Negative sentiment spike
        tone_vol = sentiment_data.get("tone_volatility", 0)
        if tone_vol > 20:
            warnings.append("Significant volatility in news sentiment detected")
        
        # High keyword frequency
        keyword_freq = sentiment_data.get("keyword_frequency", 0)
        if keyword_freq > 15:
            warnings.append("Multiple instances of corruption-related keywords")
        
        # Coverage increase
        coverage_ch = sentiment_data.get("coverage_change", 0)
        if coverage_ch > 0.5:
            warnings.append("Coverage of this PA is significantly increasing")
        
        return " | ".join(warnings) if warnings else None
    
    def _untrained_prediction(self) -> Dict:
        """Return default prediction when model is untrained"""
        return {
            "success": True,
            "predicted_ci": 0.5,
            "confidence": 0.0,
            "drivers": {
                "sentiment_impact": 0.0,
                "keyword_frequency_impact": 0.0,
                "tone_volatility_impact": 0.0,
                "coverage_change_impact": 0.0,
                "historical_correlation_impact": 0.0
            },
            "interpretation": "⚠️ Model not yet trained - prediction unavailable",
            "warning": "Insufficient training data for accurate predictions",
            "model_version": self.model_version
        }
    
    def _save_model(self):
        """Save trained model to disk"""
        try:
            MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(MODEL_PATH, 'wb') as f:
                pickle.dump({
                    'model': self.model,
                    'scaler': self.scaler,
                    'version': self.model_version,
                    'timestamp': datetime.now()
                }, f)
            logger.info(f"Model saved to {MODEL_PATH}")
        except Exception as e:
            logger.error(f"Failed to save model: {str(e)}")
