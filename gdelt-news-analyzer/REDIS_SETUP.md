# Redis Cache Setup - GDELT News Analyzer

## Overview

The GDELT News Analyzer now uses **Redis** for temporary data caching instead of persistent DuckDB storage. This provides:

- ✅ **Zero Persistence**: Data is only cached temporarily for visualization
- ✅ **Scalable**: Redis handles high-frequency GDELT API queries
- ✅ **Flexible TTL**: Configurable cache lifetimes (1h for views, 24h for publications)
- ✅ **Resilient**: In-memory fallback if Redis unavailable

## Architecture

```
GDELT API Request
    ↓
Check Redis Cache (redis://host:6379/1)
    ├─ Cache HIT → Return cached data (1-5ms)
    └─ Cache MISS → 
        ├─ Fetch from GDELT
        ├─ Process/Analyze
        └─ Store in Redis (with TTL)
```

## Configuration

### Environment Variables

```env
# Docker/Production
REDIS_URL=redis://redis-dev:6379/1
REDIS_CACHE_TTL=3600           # 1 hour (timeline, sentiment, articles, prediction)
REDIS_PUBLICATION_TTL=86400    # 24 hours (published reports)
REDIS_FALLBACK_ENABLED=true    # Enable in-memory fallback if Redis down
```

### Docker Compose Setup

The `docker-compose-dev.yml` includes:

```yaml
redis:
  image: redis:7-alpine
  container_name: redis-dev
  ports:
    - "6379:6379"
  healthcheck:
    test: ["CMD", "redis-cli", "ping"]
    interval: 5s
    timeout: 3s
    retries: 30

gdelt-news-analyzer:
  depends_on:
    redis:
      condition: service_healthy
  environment:
    - REDIS_URL=redis://redis-dev:6379/1
```

## Starting the Service

### Option 1: Docker Compose (Recommended)

```bash
# Start entire stack with Redis
docker-compose -f docker-compose-dev.yml up -d redis gdelt-news-analyzer

# Verify Redis is running
docker exec redis-dev redis-cli ping
# Output: PONG

# Check GDELT service health
curl http://localhost:9001/api/news/health
```

### Option 2: Local Development (requires local Redis)

```bash
# Install Redis locally
# macOS
brew install redis

# Start Redis server
redis-server

# Run GDELT service
cd gdelt-news-analyzer
python -m uvicorn main:app --reload --port 9001
```

## API Endpoints

### Cache Management

**Get Cache Statistics**
```bash
curl http://localhost:9001/api/news/cache/stats
```

Response:
```json
{
  "backend": "Redis",
  "connected": true,
  "used_memory": "2.5M",
  "connected_clients": 2,
  "total_commands": 1234,
  "cache_ttl_seconds": 3600,
  "publication_ttl_seconds": 86400
}
```

**Clear PA Cache**
```bash
curl -X DELETE http://localhost:9001/api/news/cache/{codice_fiscale_sa}
```

Response:
```json
{
  "message": "Cache cleared for PA",
  "items_deleted": 4
}
```

### Data Endpoints (with Redis Caching)

**Timeline** (1h cache)
```bash
curl "http://localhost:9001/api/news/timeline?codice_fiscale_sa=XXX&timespan=90d"
```

**Sentiment Analysis** (1h cache)
```bash
curl "http://localhost:9001/api/news/sentiment?codice_fiscale_sa=XXX&timespan=90d"
```

**Articles** (1h cache)
```bash
curl "http://localhost:9001/api/news/articles?codice_fiscale_sa=XXX&limit=10&days=90"
```

**Corruption Prediction** (1h cache)
```bash
curl "http://localhost:9001/api/news/predict?codice_fiscale_sa=XXX&days=90"
```

### Publication Endpoints (24h cache)

**Create Publication**
```bash
curl -X POST "http://localhost:9001/api/news/publish" \
  -G --data-urlencode "codice_fiscale_sa=XXX" \
  --data-urlencode "data_type=all"
```

Response:
```json
{
  "publication_id": "550e8400-e29b-41d4-a716-446655440000",
  "created_at": "2026-02-28T10:30:00",
  "view_url": "/api/news/publication/550e8400-e29b-41d4-a716-446655440000",
  "export_url": "/api/news/publication/550e8400-e29b-41d4-a716-446655440000/export",
  "num_sections": 4
}
```

**View Publication**
```bash
curl "http://localhost:9001/api/news/publication/{publication_id}"
```

## Monitoring

### Redis CLI

```bash
# Connect to Redis
docker exec -it redis-dev redis-cli -n 1

# Check all keys
KEYS *

# Get key info
GET news:codice_fiscale:timeline:90d

# Monitor live commands
MONITOR
```

### Service Logs

```bash
# Docker logs
docker logs -f gdelt-news-analyzer-dev

# Look for Redis indicators
# ✓ Connected to Redis at redis-dev:6379/db1
# ✓ Timeline found in Redis cache
# ✓ Cached timeline in Redis
```

## Troubleshooting

### Redis Connection Issues

```bash
# Check Redis is running
docker ps | grep redis-dev

# Check Redis health
docker exec redis-dev redis-cli ping

# Check network connectivity
docker network ls
docker network inspect backend-dev
```

### Cache Not Working

1. **Verify Redis is available**:
   ```bash
   curl http://localhost:9001/api/news/cache/stats
   ```
   Should show `"backend": "Redis"` and `"connected": true`

2. **Check REDIS_URL format**:
   - Docker: `redis://redis-dev:6379/1`
   - Local: `redis://localhost:6379/1`

3. **Verify fallback is working**:
   If Redis fails, service falls back to in-memory cache
   ```bash
   curl http://localhost:9001/api/news/cache/stats
   ```
   Should show `"backend": "In-Memory"`

### Memory Issues

```bash
# Check Redis memory usage
docker exec redis-dev redis-cli -n 1 INFO memory

# Clear old cache manually
docker exec redis-dev redis-cli -n 1 FLUSHDB
```

## Performance Metrics

Typical response times:

| Scenario | Time | Notes |
|----------|------|-------|
| Cache HIT (Redis) | 1-5ms | Direct Redis lookup |
| Cache MISS + GDELT | 2-5s | API call + processing |
| Publication retrieval | 1-10ms | Redis lookup |

## TTL Configuration

Default values:

- **Cache TTL (1 hour)**: Timeline, Sentiment, Articles, Prediction
  - Allows recent PA updates visible within analysis window
  - Reduces GDELT API calls for same PA/timespan

- **Publication TTL (24 hours)**: Published reports
  - Allows sharing links for 24 hours
  - Auto-cleanup after expiry

Customize via environment variables:

```env
REDIS_CACHE_TTL=7200           # Change to 2 hours
REDIS_PUBLICATION_TTL=604800   # Change to 7 days
```

## Next Steps

1. **Test with sample PA codes**:
   ```bash
   curl "http://localhost:9001/api/news/timeline?codice_fiscale_sa=12345678901&timespan=90d"
   ```

2. **Create publications** via `/publish` endpoint

3. **Monitor cache** via `/cache/stats` endpoint

4. **Customize TTL** values in `.env` file based on usage patterns
