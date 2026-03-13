"""Redis cache service for temporary data storage"""
import json
import redis
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from loguru import logger
from pathlib import Path
import os
from urllib.parse import urlparse

class RedisCache:
    """Redis caching layer for news data visualization"""
    
    def __init__(self, redis_url: Optional[str] = None, cache_ttl: Optional[int] = None, 
                 publication_ttl: Optional[int] = None, fallback_enabled: bool = True):
        """
        Initialize Redis cache connection
        
        Args:
            redis_url: Redis connection URL (e.g., redis://host:port/db)
            cache_ttl: Time to live for cached data in seconds (default: 3600)
            publication_ttl: Time to live for publications in seconds (default: 86400)
            fallback_enabled: Enable in-memory fallback if Redis unavailable
        """
        # Import config lazily to avoid circular imports
        try:
            from app.config import REDIS_URL, REDIS_CACHE_TTL, REDIS_PUBLICATION_TTL, REDIS_FALLBACK_ENABLED
            self.redis_url = redis_url or REDIS_URL
            self.cache_ttl = cache_ttl or REDIS_CACHE_TTL
            self.publication_ttl = publication_ttl or REDIS_PUBLICATION_TTL
            self.fallback_enabled = fallback_enabled and REDIS_FALLBACK_ENABLED
        except ImportError:
            self.redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379/0")
            self.cache_ttl = cache_ttl or int(os.getenv("REDIS_CACHE_TTL", "3600"))
            self.publication_ttl = publication_ttl or int(os.getenv("REDIS_PUBLICATION_TTL", "86400"))
            self.fallback_enabled = fallback_enabled
        
        self._init_redis_connection()
    
    def _init_redis_connection(self):
        """Initialize Redis connection from URL"""
        try:
            # Parse Redis URL: redis://host:port/db
            parsed = urlparse(self.redis_url)
            host = parsed.hostname or "localhost"
            port = parsed.port or 6379
            db = int(parsed.path[1:]) if parsed.path else 0
            
            self.client = redis.Redis(
                host=host,
                port=port,
                db=db,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_keepalive=True
            )
            # Test connection
            self.client.ping()
            logger.info(f"✓ Connected to Redis at {host}:{port}/db{db}")
            self.connected = True
        except Exception as e:
            logger.warning(f"Redis connection failed: {e}")
            if self.fallback_enabled:
                logger.info("Using in-memory cache fallback")
                self.connected = False
                self.memory_cache = {}
            else:
                raise
    
    @property
    def disabled(self) -> bool:
        """Cache completamente disabilitata via env CACHE_DISABLED=1"""
        return os.getenv("CACHE_DISABLED", "0") == "1"

    def _make_key(self, pa_code: str, data_type: str, timespan: str = "90d") -> str:
        """Generate consistent Redis key"""
        return f"news:{pa_code}:{data_type}:{timespan}"
    
    # TIMELINE OPERATIONS
    
    def cache_timeline(self, pa_code: str, timespan: str, timeline_data: Dict[str, Any]) -> bool:
        """Cache timeline data"""
        try:
            key = self._make_key(pa_code, "timeline", timespan)
            value = json.dumps(timeline_data)
            
            if self.connected:
                self.client.setex(key, self.cache_ttl, value)
            else:
                self.memory_cache[key] = {"data": value, "expires": datetime.now() + timedelta(seconds=self.cache_ttl)}
            
            logger.info(f"Cached timeline for {pa_code}")
            return True
        except Exception as e:
            logger.error(f"Cache timeline error: {e}")
            return False
    
    def get_timeline(self, pa_code: str, timespan: str = "90d") -> Optional[Dict[str, Any]]:
        """Retrieve cached timeline data"""
        if self.disabled: return None
        try:
            key = self._make_key(pa_code, "timeline", timespan)
            
            if self.connected:
                value = self.client.get(key)
            else:
                cached = self.memory_cache.get(key)
                if cached and datetime.now() < cached["expires"]:
                    value = cached["data"]
                else:
                    value = None
            
            if value:
                logger.info(f"Retrieved timeline from cache for {pa_code}")
                return json.loads(value)
            else:
                logger.info(f"Timeline cache miss for {pa_code}")
                return None
        except Exception as e:
            logger.error(f"Get timeline error: {e}")
            return None
    
    # SENTIMENT OPERATIONS
    
    def cache_sentiment(self, pa_code: str, timespan: str, sentiment_data: Dict[str, Any]) -> bool:
        """Cache sentiment analysis data"""
        try:
            key = self._make_key(pa_code, "sentiment", timespan)
            value = json.dumps(sentiment_data)
            
            if self.connected:
                self.client.setex(key, self.cache_ttl, value)
            else:
                self.memory_cache[key] = {"data": value, "expires": datetime.now() + timedelta(seconds=self.cache_ttl)}
            
            logger.info(f"Cached sentiment for {pa_code}")
            return True
        except Exception as e:
            logger.error(f"Cache sentiment error: {e}")
            return False
    
    def get_sentiment(self, pa_code: str, timespan: str = "90d") -> Optional[Dict[str, Any]]:
        """Retrieve cached sentiment data"""
        if self.disabled: return None
        try:
            key = self._make_key(pa_code, "sentiment", timespan)
            
            if self.connected:
                value = self.client.get(key)
            else:
                cached = self.memory_cache.get(key)
                if cached and datetime.now() < cached["expires"]:
                    value = cached["data"]
                else:
                    value = None
            
            if value:
                logger.info(f"Retrieved sentiment from cache for {pa_code}")
                return json.loads(value)
            else:
                logger.info(f"Sentiment cache miss for {pa_code}")
                return None
        except Exception as e:
            logger.error(f"Get sentiment error: {e}")
            return None
    
    # ARTICLES OPERATIONS
    
    def cache_articles(self, pa_code: str, timespan: str, articles_data: Dict[str, Any]) -> bool:
        """Cache articles data"""
        try:
            key = self._make_key(pa_code, "articles", timespan)
            value = json.dumps(articles_data)
            
            if self.connected:
                self.client.setex(key, self.cache_ttl, value)
            else:
                self.memory_cache[key] = {"data": value, "expires": datetime.now() + timedelta(seconds=self.cache_ttl)}
            
            logger.info(f"Cached articles for {pa_code}")
            return True
        except Exception as e:
            logger.error(f"Cache articles error: {e}")
            return False
    
    def get_articles(self, pa_code: str, timespan: str = "90d") -> Optional[Dict[str, Any]]:
        """Retrieve cached articles data"""
        if self.disabled: return None
        try:
            key = self._make_key(pa_code, "articles", timespan)
            
            if self.connected:
                value = self.client.get(key)
            else:
                cached = self.memory_cache.get(key)
                if cached and datetime.now() < cached["expires"]:
                    value = cached["data"]
                else:
                    value = None
            
            if value:
                logger.info(f"Retrieved articles from cache for {pa_code}")
                return json.loads(value)
            else:
                logger.info(f"Articles cache miss for {pa_code}")
                return None
        except Exception as e:
            logger.error(f"Get articles error: {e}")
            return None
    
    # PREDICTION OPERATIONS
    
    def cache_prediction(self, pa_code: str, prediction_data: Dict[str, Any]) -> bool:
        """Cache prediction data"""
        try:
            key = self._make_key(pa_code, "prediction", "current")
            value = json.dumps(prediction_data)
            
            if self.connected:
                self.client.setex(key, self.cache_ttl, value)
            else:
                self.memory_cache[key] = {"data": value, "expires": datetime.now() + timedelta(seconds=self.cache_ttl)}
            
            logger.info(f"Cached prediction for {pa_code}")
            return True
        except Exception as e:
            logger.error(f"Cache prediction error: {e}")
            return False
    
    def get_prediction(self, pa_code: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached prediction data"""
        if self.disabled: return None
        try:
            key = self._make_key(pa_code, "prediction", "current")
            
            if self.connected:
                value = self.client.get(key)
            else:
                cached = self.memory_cache.get(key)
                if cached and datetime.now() < cached["expires"]:
                    value = cached["data"]
                else:
                    value = None
            
            if value:
                logger.info(f"Retrieved prediction from cache for {pa_code}")
                return json.loads(value)
            else:
                logger.info(f"Prediction cache miss for {pa_code}")
                return None
        except Exception as e:
            logger.error(f"Get prediction error: {e}")
            return None
    
    # PUBLICATION OPERATIONS (per pagina pubblicazione)
    
    def cache_publication(self, pa_code: str, publication_id: str, pub_data: Dict[str, Any]) -> bool:
        """Cache publication data for sharing/export"""
        try:
            key = f"publication:{pa_code}:{publication_id}"
            value = json.dumps(pub_data)
            
            if self.connected:
                # Publications live longer (24 hours by default)
                self.client.setex(key, self.publication_ttl, value)
            else:
                self.memory_cache[key] = {"data": value, "expires": datetime.now() + timedelta(seconds=self.publication_ttl)}
            
            logger.info(f"Cached publication {publication_id} for {pa_code}")
            return True
        except Exception as e:
            logger.error(f"Cache publication error: {e}")
            return False
    
    def get_publication(self, pa_code: str, publication_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached publication data"""
        if self.disabled: return None
        try:
            key = f"publication:{pa_code}:{publication_id}"
            
            if self.connected:
                value = self.client.get(key)
            else:
                cached = self.memory_cache.get(key)
                if cached and datetime.now() < cached["expires"]:
                    value = cached["data"]
                else:
                    value = None
            
            if value:
                logger.info(f"Retrieved publication {publication_id} from cache")
                return json.loads(value)
            else:
                logger.info(f"Publication {publication_id} cache miss")
                return None
        except Exception as e:
            logger.error(f"Get publication error: {e}")
            return None
    
    def list_publications(self, pa_code: str) -> List[str]:
        """List all publications for a PA"""
        try:
            pattern = f"publication:{pa_code}:*"
            
            if self.connected:
                keys = self.client.keys(pattern)
            else:
                keys = [k for k in self.memory_cache.keys() if k.startswith(pattern)]
            
            logger.info(f"Found {len(keys)} publications for {pa_code}")
            return keys
        except Exception as e:
            logger.error(f"List publications error: {e}")
            return []
    
    # AI ANALYSIS CACHE (Groq deep-search, TTL 2h)

    def cache_ai_analysis(self, pa_code: str, timespan: str, data: Dict[str, Any]) -> bool:
        """Cache Groq AI analysis result"""
        try:
            key = f"ai_analysis:{pa_code}:{timespan}"
            value = json.dumps(data)
            ttl = 7200  # 2 hours
            if self.connected:
                self.client.setex(key, ttl, value)
            else:
                self.memory_cache[key] = {"data": value, "expires": datetime.now() + timedelta(seconds=ttl)}
            logger.info(f"Cached AI analysis for {pa_code}/{timespan}")
            return True
        except Exception as e:
            logger.error(f"Cache ai_analysis error: {e}")
            return False

    def get_ai_analysis(self, pa_code: str, timespan: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached AI analysis"""
        if self.disabled: return None
        try:
            key = f"ai_analysis:{pa_code}:{timespan}"
            if self.connected:
                value = self.client.get(key)
            else:
                cached = self.memory_cache.get(key)
                value = cached["data"] if (cached and datetime.now() < cached["expires"]) else None
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Get ai_analysis error: {e}")
            return None

    # UTILITY OPERATIONS
    
    def clear_pa_cache(self, pa_code: str) -> bool:
        """Clear ALL cache for a specific PA (news, rss, ai_analysis, publication)"""
        try:
            # All key prefixes that contain pa_code
            patterns = [
                f"news:{pa_code}:*",
                f"rss:{pa_code}:*",
                f"ai_analysis:{pa_code}:*",
                f"publication:{pa_code}:*",
            ]

            if self.connected:
                all_keys = []
                for pattern in patterns:
                    all_keys.extend(self.client.keys(pattern))
                if all_keys:
                    self.client.delete(*all_keys)
                logger.info(f"Cleared {len(all_keys)} cache entries for {pa_code}")
            else:
                prefixes = tuple(p.rstrip("*") for p in patterns)
                keys_to_delete = [
                    k for k in self.memory_cache.keys()
                    if any(k.startswith(pref) for pref in prefixes)
                ]
                for k in keys_to_delete:
                    del self.memory_cache[k]
                logger.info(f"Cleared {len(keys_to_delete)} cache entries for {pa_code}")

            return True
        except Exception as e:
            logger.error(f"Clear cache error: {e}")
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        try:
            if self.connected:
                info = self.client.info()
                return {
                    "backend": "Redis",
                    "connected": True,
                    "used_memory": info.get("used_memory_human", "N/A"),
                    "connected_clients": info.get("connected_clients", 0),
                    "total_commands": info.get("total_commands_processed", 0),
                    "cache_ttl_seconds": self.cache_ttl,
                    "publication_ttl_seconds": self.publication_ttl
                }
            else:
                return {
                    "backend": "In-Memory",
                    "connected": False,
                    "cached_items": len(self.memory_cache),
                    "cache_ttl_seconds": self.cache_ttl,
                    "publication_ttl_seconds": self.publication_ttl
                }
        except Exception as e:
            logger.error(f"Cache stats error: {e}")
            return {"error": str(e)}
