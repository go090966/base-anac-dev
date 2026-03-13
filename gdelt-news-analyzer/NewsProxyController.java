package it.anticorruzione.dev.documentmanager.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.client.RestClientException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.HashMap;
import java.util.Map;

/**
 * Proxy controller for GDELT News Analyzer service
 * 
 * Forwards requests from frontend to the autonomous GDELT News Analyzer microservice
 * running on port 9001 (http://gdelt-news-analyzer:9001)
 * 
 * All endpoints accept 'codice_fiscale_sa' parameter for PA fiscal code filtering.
 */
@RestController
@RequestMapping("/api/news")
@CrossOrigin(origins = "*", allowedHeaders = "*")
public class NewsProxyController {

    private static final Logger logger = LoggerFactory.getLogger(NewsProxyController.class);
    private static final String NEWS_API_BASE = "http://gdelt-news-analyzer:9001/api/news";
    private static final long REQUEST_TIMEOUT = 10000; // 10 seconds

    @Autowired
    private RestTemplate restTemplate;

    /**
     * GET /api/news/health
     * Check health status of GDELT News Analyzer service
     */
    @GetMapping("/health")
    public ResponseEntity<?> newsHealth() {
        logger.info("Health check request");
        return this.proxyRequest(NEWS_API_BASE + "/health");
    }

    /**
     * GET /api/news/timeline
     * Get news coverage timeline for a PA
     * 
     * @param codice_fiscale_sa PA fiscal code (required)
     * @param timespan Number of days (default: 90d)
     * @return TimelineResponse with dates, coverage volume, article count, average tone
     */
    @GetMapping("/timeline")
    public ResponseEntity<?> newsTimeline(
            @RequestParam(required = true) String codice_fiscale_sa,
            @RequestParam(defaultValue = "90d") String timespan) {
        
        if (!this.isValidFiscalCode(codice_fiscale_sa)) {
            return this.errorResponse(HttpStatus.BAD_REQUEST, 
                "Invalid fiscal code format");
        }
        
        logger.info("Timeline request for PA: {} with timespan: {}", 
            codice_fiscale_sa, timespan);
        
        String url = String.format("%s/timeline?codice_fiscale_sa=%s&timespan=%s",
            NEWS_API_BASE, codice_fiscale_sa, timespan);
        
        return this.proxyRequest(url);
    }

    /**
     * GET /api/news/sentiment
     * Get sentiment distribution for a PA
     * 
     * @param codice_fiscale_sa PA fiscal code (required)
     * @param timespan Number of days (default: 90d)
     * @return SentimentResponse with tone distribution, themes, keywords, trend
     */
    @GetMapping("/sentiment")
    public ResponseEntity<?> newsSentiment(
            @RequestParam(required = true) String codice_fiscale_sa,
            @RequestParam(defaultValue = "90d") String timespan) {
        
        if (!this.isValidFiscalCode(codice_fiscale_sa)) {
            return this.errorResponse(HttpStatus.BAD_REQUEST, 
                "Invalid fiscal code format");
        }
        
        logger.info("Sentiment request for PA: {} with timespan: {}", 
            codice_fiscale_sa, timespan);
        
        String url = String.format("%s/sentiment?codice_fiscale_sa=%s&timespan=%s",
            NEWS_API_BASE, codice_fiscale_sa, timespan);
        
        return this.proxyRequest(url);
    }

    /**
     * GET /api/news/articles
     * Get recent articles mentioning a PA with risk keywords
     * 
     * @param codice_fiscale_sa PA fiscal code (required)
     * @param limit Number of articles to return (default: 10)
     * @param days Days to search back (default: 90)
     * @return ArticlesResponse with article list including tone, themes, keywords
     */
    @GetMapping("/articles")
    public ResponseEntity<?> newsArticles(
            @RequestParam(required = true) String codice_fiscale_sa,
            @RequestParam(defaultValue = "10") int limit,
            @RequestParam(defaultValue = "90") int days) {
        
        if (!this.isValidFiscalCode(codice_fiscale_sa)) {
            return this.errorResponse(HttpStatus.BAD_REQUEST, 
                "Invalid fiscal code format");
        }
        
        logger.info("Articles request for PA: {} with limit: {} and days: {}", 
            codice_fiscale_sa, limit, days);
        
        String url = String.format("%s/articles?codice_fiscale_sa=%s&limit=%d&days=%d",
            NEWS_API_BASE, codice_fiscale_sa, limit, days);
        
        return this.proxyRequest(url);
    }

    /**
     * GET /api/news/predict
     * Predict corruption index based on news sentiment
     * 
     * Uses Ridge Regression ML model trained on historical ANAC + news data
     * 
     * @param codice_fiscale_sa PA fiscal code (required)
     * @param days Days of historical data to consider (default: 90)
     * @return PredictionResponse with predicted CI, confidence, drivers, interpretation
     */
    @GetMapping("/predict")
    public ResponseEntity<?> predictCorruptionIndex(
            @RequestParam(required = true) String codice_fiscale_sa,
            @RequestParam(defaultValue = "90") int days) {
        
        if (!this.isValidFiscalCode(codice_fiscale_sa)) {
            return this.errorResponse(HttpStatus.BAD_REQUEST, 
                "Invalid fiscal code format");
        }
        
        logger.info("Prediction request for PA: {} with {} days", 
            codice_fiscale_sa, days);
        
        String url = String.format("%s/predict?codice_fiscale_sa=%s&days=%d",
            NEWS_API_BASE, codice_fiscale_sa, days);
        
        return this.proxyRequest(url);
    }

    /**
     * Proxy a request to the GDELT News Analyzer service
     * 
     * @param url Full URL to proxy to
     * @return ResponseEntity with service response or error
     */
    private ResponseEntity<?> proxyRequest(String url) {
        try {
            logger.debug("Proxying request to: {}", url);
            
            ResponseEntity<Map> response = this.restTemplate.getForEntity(
                url, Map.class);
            
            logger.debug("Response status: {}", response.getStatusCode());
            return response;
            
        } catch (RestClientException e) {
            logger.error("Error proxying request to {}: {}", url, e.getMessage());
            return this.errorResponse(HttpStatus.SERVICE_UNAVAILABLE,
                "GDELT News Analyzer service unavailable",
                e.getMessage());
                
        } catch (Exception e) {
            logger.error("Unexpected error during proxy request: {}", e.getMessage(), e);
            return this.errorResponse(HttpStatus.INTERNAL_SERVER_ERROR,
                "Internal server error during news proxy request",
                e.getMessage());
        }
    }

    /**
     * Validate Italian fiscal code format
     * Basic validation: 16 alphanumeric characters
     */
    private boolean isValidFiscalCode(String code) {
        if (code == null || code.isEmpty()) {
            return false;
        }
        // Italian fiscal code: 16 characters, alphanumeric
        return code.matches("[A-Za-z0-9]{16}");
    }

    /**
     * Create error response
     */
    private ResponseEntity<?> errorResponse(HttpStatus status, String message) {
        Map<String, Object> errorBody = new HashMap<>();
        errorBody.put("error", message);
        errorBody.put("status", status.value());
        errorBody.put("timestamp", System.currentTimeMillis());
        return ResponseEntity.status(status).body(errorBody);
    }

    /**
     * Create error response with details
     */
    private ResponseEntity<?> errorResponse(HttpStatus status, String message, String details) {
        Map<String, Object> errorBody = new HashMap<>();
        errorBody.put("error", message);
        errorBody.put("details", details);
        errorBody.put("status", status.value());
        errorBody.put("timestamp", System.currentTimeMillis());
        return ResponseEntity.status(status).body(errorBody);
    }
}
