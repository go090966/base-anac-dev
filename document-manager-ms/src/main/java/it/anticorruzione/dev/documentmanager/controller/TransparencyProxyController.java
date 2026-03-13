package it.anticorruzione.dev.documentmanager.controller;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.util.UriComponentsBuilder;

import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.HttpServerErrorException;

import javax.annotation.PostConstruct;
import javax.servlet.http.HttpServletRequest;
import java.io.IOException;
import java.io.InputStream;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.util.Enumeration;
import java.util.Map;

import org.springframework.util.StreamUtils;
import org.springframework.web.servlet.mvc.method.annotation.StreamingResponseBody;

/**
 * Proxy controller che inoltra richieste al servizio pt-scraper-bfs
 * (Piattaforma Trasparenza). Espone gli endpoint sotto /api/v1/transparency/*
 * e li inoltra al backend Python.
 */
@RestController
@RequestMapping("/api/v1/transparency")
public class TransparencyProxyController {

    private static final Logger logger = LoggerFactory.getLogger(TransparencyProxyController.class);

    @Value("${transparency.service.url:http://localhost:18081}")
    private String transparencyServiceUrl;

    @Value("${transparency.proxy.read-timeout-ms:600000}")
    private int proxyReadTimeoutMs;

    @Value("${elysia.service.url:http://elysia-dev:8000}")
    private String elysiaServiceUrl;

    private RestTemplate restTemplate;
    /** Dedicated RestTemplate for SSE/stream endpoints with 5-min read timeout */
    private RestTemplate streamRestTemplate;

    @PostConstruct
    public void init() {
        SimpleClientHttpRequestFactory factory = new SimpleClientHttpRequestFactory();
        factory.setConnectTimeout(15_000);   // 15s connection timeout
        factory.setReadTimeout(proxyReadTimeoutMs);
        this.restTemplate = new RestTemplate(factory);

        SimpleClientHttpRequestFactory streamFactory = new SimpleClientHttpRequestFactory();
        streamFactory.setConnectTimeout(15_000);
        streamFactory.setReadTimeout(300_000); // 5min for SSE streams (LLM can be slow)
        this.streamRestTemplate = new RestTemplate(streamFactory);

        logger.info("TransparencyProxyController initialized, upstream: {}", transparencyServiceUrl);
    }

    // ── IPA / Amministrazioni ──────────────────────────────────────

    @GetMapping("/administrations")
    public ResponseEntity<?> searchAdministrations(
            @RequestParam(defaultValue = "") String q,
            @RequestParam(defaultValue = "10") int limit) {
        String url = transparencyServiceUrl + "/api/administrations?q=" + q + "&limit=" + limit;
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/pas")
    public ResponseEntity<?> listPas(@RequestParam(defaultValue = "200") int limit) {
        String url = transparencyServiceUrl + "/api/pas?limit=" + limit;
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/administrations/{code}")
    public ResponseEntity<?> getAdministration(@PathVariable String code) {
        String url = transparencyServiceUrl + "/api/administrations/" + code;
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/pa/{code}/transparency-url")
    public ResponseEntity<?> getTransparencyUrl(@PathVariable String code) {
        String url = transparencyServiceUrl + "/api/pa/" + code + "/transparency-url";
        return proxy(url, HttpMethod.GET, null);
    }

    // ── Struttura / Crawl ──────────────────────────────────────────

    @PostMapping("/pa/{paId}/crawl")
    public ResponseEntity<?> startCrawl(@PathVariable String paId, @RequestBody String body) {
        String url = transparencyServiceUrl + "/api/pa/" + paId + "/crawl";
        return proxy(url, HttpMethod.POST, body);
    }

    @GetMapping("/pa/{paId}/structure")
    public ResponseEntity<?> getStructure(
            @PathVariable String paId,
            @RequestParam(required = false) String url,
            @RequestParam(defaultValue = "false") boolean fresh,
            @RequestParam(required = false) String schema) {
        UriComponentsBuilder builder = UriComponentsBuilder
                .fromHttpUrl(transparencyServiceUrl + "/api/pa/" + paId + "/structure");
        if (url != null) builder.queryParam("url", url);
        if (fresh) builder.queryParam("fresh", true);
        if (schema != null) builder.queryParam("schema", schema);
        return proxy(builder.toUriString(), HttpMethod.GET, null);
    }

    @GetMapping("/pa/{paId}/files")
    public ResponseEntity<?> getFiles(
            @PathVariable String paId,
            @RequestParam(required = false) String url,
            @RequestParam(required = false) String q,
            @RequestParam(defaultValue = "5000") int limit) {
        UriComponentsBuilder builder = UriComponentsBuilder
                .fromHttpUrl(transparencyServiceUrl + "/api/pa/" + paId + "/files")
                .queryParam("limit", limit);
        if (url != null) builder.queryParam("url", url);
        if (q != null) builder.queryParam("q", q);
        return proxy(builder.toUriString(), HttpMethod.GET, null);
    }

    // ── Analisi ────────────────────────────────────────────────────

    @GetMapping("/pa/{paId}/analysis/strategic")
    public ResponseEntity<?> analysisStrategic(
            @PathVariable String paId,
            @RequestParam(defaultValue = "Bilanci") String theme,
            @RequestParam(defaultValue = "500") int limit) {
        String url = transparencyServiceUrl + "/api/pa/" + paId + "/analysis/strategic?theme=" + theme + "&limit=" + limit;
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/pa/{paId}/audit/bilanci")
    public ResponseEntity<?> auditBilanci(
            @PathVariable String paId,
            @RequestParam(defaultValue = "500") int limit) {
        String url = transparencyServiceUrl + "/api/pa/" + paId + "/audit/bilanci?limit=" + limit;
        return proxy(url, HttpMethod.GET, null);
    }

    @PostMapping("/analyze")
    public ResponseEntity<?> analyzeDocument(@RequestBody String body) {
        String url = transparencyServiceUrl + "/api/analyze";
        return proxy(url, HttpMethod.POST, body);
    }

    // ── RAG / Chat ─────────────────────────────────────────────────

    @PostMapping("/pipeline/rag/pdf")
    public ResponseEntity<?> ragPdf(@RequestBody String body) {
        String url = transparencyServiceUrl + "/api/pipeline/rag/pdf";
        return proxy(url, HttpMethod.POST, body);
    }

    @PostMapping("/rag/sessions")
    public ResponseEntity<?> ragCreateSession(@RequestBody String body) {
        String url = transparencyServiceUrl + "/api/rag/sessions";
        return proxy(url, HttpMethod.POST, body);
    }

    @PostMapping("/rag/validate-documents")
    public ResponseEntity<?> ragValidateDocuments(@RequestBody String body) {
        String url = transparencyServiceUrl + "/api/rag/validate-documents";
        return proxy(url, HttpMethod.POST, body);
    }

    @GetMapping("/rag/sessions/{sessionId}/sources")
    public ResponseEntity<?> ragSources(@PathVariable String sessionId) {
        String url = transparencyServiceUrl + "/api/rag/sessions/" + sessionId + "/sources";
        return proxy(url, HttpMethod.GET, null);
    }

    @PostMapping(value = "/rag/chat/{sessionId}/stream", produces = "text/event-stream")
    public ResponseEntity<StreamingResponseBody> ragChatStream(@PathVariable String sessionId, @RequestBody String body) {
        String url = transparencyServiceUrl + "/api/rag/chat/" + sessionId + "/stream";
        logger.info("RAG chat stream proxy → {}", url);

        StreamingResponseBody stream = outputStream -> {
            try {
                streamRestTemplate.execute(
                    URI.create(url),
                    HttpMethod.POST,
                    request -> {
                        request.getHeaders().setContentType(MediaType.APPLICATION_JSON);
                        request.getBody().write(body.getBytes(StandardCharsets.UTF_8));
                    },
                    response -> {
                        try (InputStream is = response.getBody()) {
                            byte[] buffer = new byte[256];
                            int bytesRead;
                            while ((bytesRead = is.read(buffer)) != -1) {
                                outputStream.write(buffer, 0, bytesRead);
                                outputStream.flush();
                            }
                        }
                        return null;
                    }
                );
            } catch (Exception e) {
                logger.error("RAG chat stream error: {}", e.getMessage());
                String errorEvent = "event: error\ndata: {\"error\":\"" +
                        e.getMessage().replace("\"", "'") + "\"}\n\n";
                outputStream.write(errorEvent.getBytes(StandardCharsets.UTF_8));
                outputStream.flush();
            }
        };

        HttpHeaders responseHeaders = new HttpHeaders();
        responseHeaders.set("Content-Type", "text/event-stream");
        responseHeaders.set("Cache-Control", "no-cache");
        responseHeaders.set("X-Accel-Buffering", "no");
        responseHeaders.set("Connection", "keep-alive");

        return new ResponseEntity<>(stream, responseHeaders, HttpStatus.OK);
    }

    // ── Bilanci ────────────────────────────────────────────────────

    @PostMapping("/bilanci/analysis/dataset")
    public ResponseEntity<?> bilanciAnalysisDataset(@RequestBody String body) {
        String url = transparencyServiceUrl + "/api/bilanci/analysis/dataset";
        return proxy(url, HttpMethod.POST, body);
    }

    // ── Publishing / Schemi ────────────────────────────────────────

    @GetMapping("/publishing/schemas")
    public ResponseEntity<?> publishingSchemas() {
        String url = transparencyServiceUrl + "/api/publishing/schemas";
        return proxy(url, HttpMethod.GET, null);
    }

    @PostMapping("/publishing/evaluate-batch")
    public ResponseEntity<?> publishingEvaluateBatch(@RequestBody String body) {
        String url = transparencyServiceUrl + "/api/publishing/evaluate-batch";
        return proxy(url, HttpMethod.POST, body);
    }

    @PostMapping("/publishing/extract")
    public ResponseEntity<?> publishingExtract(@RequestBody String body) {
        String url = transparencyServiceUrl + "/api/publishing/extract";
        return proxy(url, HttpMethod.POST, body);
    }

    // ── Sync ───────────────────────────────────────────────────────

    @PostMapping("/sync")
    public ResponseEntity<?> startSync() {
        String url = transparencyServiceUrl + "/api/sync";
        return proxy(url, HttpMethod.POST, null);
    }

    @GetMapping("/sync/status")
    public ResponseEntity<?> getSyncStatus() {
        String url = transparencyServiceUrl + "/api/sync/status";
        return proxy(url, HttpMethod.GET, null);
    }

    // ── Download Proxy ─────────────────────────────────────────────

    @GetMapping("/download")
    public ResponseEntity<byte[]> downloadProxy(@RequestParam String url) {
        try {
            ResponseEntity<byte[]> response = restTemplate.exchange(
                    transparencyServiceUrl + "/api/download?url=" + url,
                    HttpMethod.GET,
                    null,
                    byte[].class
            );
            HttpHeaders headers = new HttpHeaders();
            if (response.getHeaders().getContentType() != null) {
                headers.setContentType(response.getHeaders().getContentType());
            }
            if (response.getHeaders().getContentDisposition().getFilename() != null) {
                headers.setContentDisposition(response.getHeaders().getContentDisposition());
            }
            return new ResponseEntity<>(response.getBody(), headers, HttpStatus.OK);
        } catch (Exception e) {
            logger.error("Download proxy error: {}", e.getMessage());
            return ResponseEntity.status(502).build();
        }
    }

    // ── Export ─────────────────────────────────────────────────────

    @GetMapping("/pa/{paId}/export")
    public ResponseEntity<?> exportPA(@PathVariable String paId,
                                      @RequestParam(defaultValue = "csv") String format) {
        String url = transparencyServiceUrl + "/api/pa/" + paId + "/export?format=" + format;
        return proxy(url, HttpMethod.GET, null);
    }

    // ── Features ───────────────────────────────────────────────────

    @GetMapping("/features")
    public ResponseEntity<?> getFeatures() {
        String url = transparencyServiceUrl + "/api/features";
        return proxy(url, HttpMethod.GET, null);
    }

    // ── Generic Proxy Method ───────────────────────────────────────

    private ResponseEntity<?> proxy(String targetUrl, HttpMethod method, String body) {
        try {
            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);

            HttpEntity<String> entity = body != null
                    ? new HttpEntity<>(body, headers)
                    : new HttpEntity<>(headers);

            ResponseEntity<String> response = restTemplate.exchange(
                    URI.create(targetUrl),
                    method,
                    entity,
                    String.class
            );

            HttpHeaders responseHeaders = new HttpHeaders();
            responseHeaders.setContentType(MediaType.APPLICATION_JSON);

            return new ResponseEntity<>(response.getBody(), responseHeaders, response.getStatusCode());
        } catch (HttpClientErrorException | HttpServerErrorException e) {
            // Forward upstream error status and body so the frontend gets the real error
            logger.error("Proxy upstream error for {}: {} {}", targetUrl, e.getStatusCode(), e.getResponseBodyAsString());
            HttpHeaders rh = new HttpHeaders();
            rh.setContentType(MediaType.APPLICATION_JSON);
            return new ResponseEntity<>(e.getResponseBodyAsString(), rh, e.getStatusCode());
        } catch (Exception e) {
            logger.error("Proxy error for {}: {}", targetUrl, e.getMessage());
            return ResponseEntity.status(HttpStatus.BAD_GATEWAY)
                    .body("{\"error\":\"Service unavailable: " + e.getMessage() + "\"}");
        }
    }

    // ── Elysia Risk Indicators API ────────────────────────────────

    @GetMapping("/risk/health")
    public ResponseEntity<?> getRiskHealth() {
        String url = elysiaServiceUrl + "/api/risk/health";
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/risk/stats")
    public ResponseEntity<?> getRiskStats(HttpServletRequest request) {
        String queryString = request.getQueryString();
        String url = elysiaServiceUrl + "/api/risk/stats" + (queryString != null ? "?" + queryString : "");
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/risk/awards")
    public ResponseEntity<?> getRiskAwards(HttpServletRequest request) {
        // Forward all query parameters
        String queryString = request.getQueryString();
        String url = elysiaServiceUrl + "/api/risk/awards" + (queryString != null ? "?" + queryString : "");
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/risk/contractors")
    public ResponseEntity<?> getRiskContractors(HttpServletRequest request) {
        String queryString = request.getQueryString();
        String url = elysiaServiceUrl + "/api/risk/contractors" + (queryString != null ? "?" + queryString : "");
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/risk/authorities")
    public ResponseEntity<?> getRiskAuthorities(HttpServletRequest request) {
        String queryString = request.getQueryString();
        String url = elysiaServiceUrl + "/api/risk/authorities" + (queryString != null ? "?" + queryString : "");
        return proxy(url, HttpMethod.GET, null);
    }

    @GetMapping("/risk/regions")
    public ResponseEntity<?> getRiskRegions(HttpServletRequest request) {
        String queryString = request.getQueryString();
        String url = elysiaServiceUrl + "/api/risk/regions" + (queryString != null ? "?" + queryString : "");
        return proxy(url, HttpMethod.GET, null);
    }
}
