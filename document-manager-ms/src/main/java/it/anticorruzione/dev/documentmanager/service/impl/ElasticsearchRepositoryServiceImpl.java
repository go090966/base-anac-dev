package it.anticorruzione.dev.documentmanager.service.impl;

import com.fasterxml.jackson.databind.ObjectMapper;
import it.anticorruzione.dev.documentmanager.dto.ElasticsearchIndexDTO;
import it.anticorruzione.dev.documentmanager.dto.ElasticsearchSearchRequest;
import it.anticorruzione.dev.documentmanager.dto.ElasticsearchSearchResponse;
import it.anticorruzione.dev.documentmanager.service.ElasticsearchRepositoryService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.elasticsearch.action.get.GetRequest;
import org.elasticsearch.action.get.GetResponse;
import org.elasticsearch.action.search.SearchRequest;
import org.elasticsearch.action.search.SearchResponse;
import org.elasticsearch.client.RequestOptions;
import org.elasticsearch.client.RestHighLevelClient;
import org.elasticsearch.client.indices.GetMappingsRequest;
import org.elasticsearch.client.indices.GetMappingsResponse;
import org.elasticsearch.cluster.metadata.MappingMetadata;
import org.elasticsearch.index.query.QueryBuilders;
import org.elasticsearch.search.builder.SearchSourceBuilder;
import org.elasticsearch.search.sort.SortOrder;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.util.Arrays;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * Implementazione del servizio per gestire gli indici e i documenti di Elasticsearch
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class ElasticsearchRepositoryServiceImpl implements ElasticsearchRepositoryService {

    private final RestHighLevelClient client;
    private final ObjectMapper objectMapper;

    @Override
    public List<ElasticsearchIndexDTO> getAllIndices() {
        try {
            log.info("Recupero lista indici da Elasticsearch");
            
            // Usa l'API _cat/indices per ottenere la lista degli indici
            org.elasticsearch.client.Request request = new org.elasticsearch.client.Request(
                "GET", "/_cat/indices?format=json"
            );
            org.elasticsearch.client.Response response = client.getLowLevelClient().performRequest(request);
            
            String responseBody = org.apache.commons.io.IOUtils.toString(
                response.getEntity().getContent(), "UTF-8"
            );
            
            List<Map<String, Object>> indicesList = objectMapper.readValue(
                responseBody, 
                objectMapper.getTypeFactory().constructCollectionType(List.class, Map.class)
            );
            
            return indicesList.stream()
                .filter(index -> !index.get("index").toString().startsWith("."))
                .map(this::mapToIndexDTO)
                .collect(Collectors.toList());
                
        } catch (Exception e) {
            log.error("Errore durante il recupero degli indici: {}", e.getMessage());
            throw new RuntimeException("Errore durante il recupero degli indici", e);
        }
    }

    @Override
    public ElasticsearchIndexDTO getIndexDetails(String indexName) {
        try {
            log.info("Recupero dettagli indice: {}", indexName);
            
            // Ottieni informazioni aggiuntive
            org.elasticsearch.client.Request catRequest = new org.elasticsearch.client.Request(
                "GET", "/_cat/indices/" + indexName + "?format=json"
            );
            org.elasticsearch.client.Response catResponse = client.getLowLevelClient().performRequest(catRequest);
            
            String catResponseBody = org.apache.commons.io.IOUtils.toString(
                catResponse.getEntity().getContent(), "UTF-8"
            );
            
            List<Map<String, Object>> catIndices = objectMapper.readValue(
                catResponseBody, 
                objectMapper.getTypeFactory().constructCollectionType(List.class, Map.class)
            );
            
            if (!catIndices.isEmpty()) {
                Map<String, Object> catIndex = catIndices.get(0);
                
                // Ottieni mapping
                MappingMetadata mappings = null;
                try {
                    GetMappingsRequest mappingsRequest = new GetMappingsRequest().indices(indexName);
                    GetMappingsResponse mappingsResponse = client.indices().getMapping(mappingsRequest, RequestOptions.DEFAULT);
                    mappings = mappingsResponse.mappings().get(indexName);
                } catch (Exception e) {
                    log.warn("Impossibile ottenere il mapping dell'indice {}: {}", indexName, e.getMessage());
                }
                
                // Ottieni settings usando API REST di basso livello
                Map<String, Object> settings = null;
                try {
                    org.elasticsearch.client.Request settingsRequest = new org.elasticsearch.client.Request(
                        "GET", "/" + indexName + "/_settings"
                    );
                    org.elasticsearch.client.Response settingsResponse = client.getLowLevelClient().performRequest(settingsRequest);
                    
                    String settingsResponseBody = org.apache.commons.io.IOUtils.toString(
                        settingsResponse.getEntity().getContent(), "UTF-8"
                    );
                    
                    Map<String, Object> settingsMap = objectMapper.readValue(
                        settingsResponseBody, 
                        objectMapper.getTypeFactory().constructMapType(Map.class, String.class, Object.class)
                    );
                    
                    settings = (Map<String, Object>) settingsMap.get(indexName);
                } catch (Exception e) {
                    log.warn("Impossibile ottenere le impostazioni dell'indice {}: {}", indexName, e.getMessage());
                }
                
                return ElasticsearchIndexDTO.builder()
                    .name(indexName)
                    .uuid((String) catIndex.get("uuid"))
                    .docsCount(parseLong(catIndex.get("docs.count")))
                    .storeSizeBytes(parseSizeBytes((String) catIndex.get("store.size")))
                    .health((String) catIndex.get("health"))
                    .status((String) catIndex.get("status"))
                    .settings(settings)
                    .mappings(mappings != null ? mappings.getSourceAsMap() : null)
                    .build();
            }
            
            throw new RuntimeException("Indice non trovato: " + indexName);
            
        } catch (Exception e) {
            log.error("Errore durante il recupero dei dettagli dell'indice {}: {}", indexName, e.getMessage());
            throw new RuntimeException("Errore durante il recupero dei dettagli dell'indice", e);
        }
    }

    @Override
    public ElasticsearchSearchResponse search(ElasticsearchSearchRequest request) {
        try {
            log.info("Ricerca su indice {}: {}", request.getIndexName(), request.getQuery());
            
            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            
            // Costruisci la query
            if (request.getField() != null && !request.getField().isEmpty()) {
                // Ricerca su campo specifico
                sourceBuilder.query(QueryBuilders.matchQuery(request.getField(), request.getQuery()));
            } else {
                // Ricerca full-text su tutti i campi
                sourceBuilder.query(QueryBuilders.multiMatchQuery(request.getQuery())
                    .fuzziness("AUTO"));
            }
            
            // Paginazione
            int from = request.getFrom() != null ? request.getFrom() : 0;
            int size = request.getSize() != null ? request.getSize() : 10;
            sourceBuilder.from(from);
            sourceBuilder.size(size);
            
            // Ordinamento
            if (request.getSortField() != null && !request.getSortField().isEmpty()) {
                SortOrder sortOrder = "DESC".equalsIgnoreCase(request.getSortOrder()) 
                    ? SortOrder.DESC 
                    : SortOrder.ASC;
                sourceBuilder.sort(request.getSortField(), sortOrder);
            }
            
            SearchRequest searchRequest = new SearchRequest(request.getIndexName());
            searchRequest.source(sourceBuilder);
            
            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            
            return ElasticsearchSearchResponse.builder()
                .indexName(request.getIndexName())
                .totalHits(response.getHits().getTotalHits().value)
                .maxScore(response.getHits().getMaxScore())
                .tookMillis(response.getTook().getMillis())
                .documents(extractDocuments(response))
                .build();
                
        } catch (Exception e) {
            log.error("Errore durante la ricerca: {}", e.getMessage());
            throw new RuntimeException("Errore durante la ricerca", e);
        }
    }

    @Override
    public Map<String, Object> getDocumentById(String indexName, String id) {
        try {
            log.info("Recupero documento {} dall'indice {}", id, indexName);
            
            GetRequest getRequest = new GetRequest(indexName, id);
            GetResponse response = client.get(getRequest, RequestOptions.DEFAULT);
            
            if (response.isExists()) {
                return response.getSourceAsMap();
            } else {
                throw new RuntimeException("Documento non trovato: " + id);
            }
            
        } catch (Exception e) {
            log.error("Errore durante il recupero del documento {}: {}", id, e.getMessage());
            throw new RuntimeException("Errore durante il recupero del documento", e);
        }
    }

    @Override
    public ElasticsearchSearchResponse getAllDocuments(String indexName, int from, int size) {
        try {
            log.info("Recupero tutti i documenti dall'indice {} (from: {}, size: {})", indexName, from, size);
            
            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            sourceBuilder.query(QueryBuilders.matchAllQuery());
            sourceBuilder.from(from);
            sourceBuilder.size(size);
            
            SearchRequest searchRequest = new SearchRequest(indexName);
            searchRequest.source(sourceBuilder);
            
            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            
            return ElasticsearchSearchResponse.builder()
                .indexName(indexName)
                .totalHits(response.getHits().getTotalHits().value)
                .maxScore(response.getHits().getMaxScore())
                .tookMillis(response.getTook().getMillis())
                .documents(extractDocuments(response))
                .build();
                
        } catch (Exception e) {
            log.error("Errore durante il recupero dei documenti: {}", e.getMessage());
            throw new RuntimeException("Errore durante il recupero dei documenti", e);
        }
    }

    @Override
    public Map<String, Object> getIndexMapping(String indexName) {
        try {
            log.info("Recupero mapping dell'indice {}", indexName);
            
            GetMappingsRequest request = new GetMappingsRequest().indices(indexName);
            GetMappingsResponse response = client.indices().getMapping(request, RequestOptions.DEFAULT);
            
            MappingMetadata mappings = response.mappings().get(indexName);
            return mappings != null ? mappings.getSourceAsMap() : null;
            
        } catch (Exception e) {
            log.error("Errore durante il recupero del mapping: {}", e.getMessage());
            throw new RuntimeException("Errore durante il recupero del mapping", e);
        }
    }

    @Override
    public Map<String, Object> getIndexSettings(String indexName) {
        try {
            log.info("Recupero impostazioni dell'indice {}", indexName);
            
            // Usa l'API REST di basso livello per ottenere le impostazioni
            org.elasticsearch.client.Request request = new org.elasticsearch.client.Request(
                "GET", "/" + indexName + "/_settings"
            );
            org.elasticsearch.client.Response response = client.getLowLevelClient().performRequest(request);
            
            String responseBody = org.apache.commons.io.IOUtils.toString(
                response.getEntity().getContent(), "UTF-8"
            );
            
            Map<String, Object> settingsMap = objectMapper.readValue(
                responseBody, 
                objectMapper.getTypeFactory().constructMapType(Map.class, String.class, Object.class)
            );
            
            // Estrai le impostazioni dell'indice specifico
            return (Map<String, Object>) settingsMap.get(indexName);
            
        } catch (Exception e) {
            log.error("Errore durante il recupero delle impostazioni: {}", e.getMessage());
            throw new RuntimeException("Errore durante il recupero delle impostazioni", e);
        }
    }

    private ElasticsearchIndexDTO mapToIndexDTO(Map<String, Object> indexData) {
        return ElasticsearchIndexDTO.builder()
            .name((String) indexData.get("index"))
            .uuid((String) indexData.get("uuid"))
            .docsCount(parseLong(indexData.get("docs.count")))
            .storeSizeBytes(parseSizeBytes((String) indexData.get("store.size")))
            .health((String) indexData.get("health"))
            .status((String) indexData.get("status"))
            .build();
    }

    private Long parseLong(Object value) {
        if (value == null) {
            return 0L;
        }
        if (value instanceof Number) {
            return ((Number) value).longValue();
        }
        try {
            return Long.parseLong(value.toString());
        } catch (NumberFormatException e) {
            return 0L;
        }
    }

    private Long parseSizeBytes(String size) {
        if (size == null || size.isEmpty()) {
            return 0L;
        }
        try {
            size = size.trim().toUpperCase();
            if (size.endsWith("KB")) {
                return Long.parseLong(size.substring(0, size.length() - 2)) * 1024;
            } else if (size.endsWith("MB")) {
                return Long.parseLong(size.substring(0, size.length() - 2)) * 1024 * 1024;
            } else if (size.endsWith("GB")) {
                return Long.parseLong(size.substring(0, size.length() - 2)) * 1024 * 1024 * 1024;
            } else if (size.endsWith("TB")) {
                return Long.parseLong(size.substring(0, size.length() - 2)) * 1024L * 1024L * 1024L * 1024L;
            } else if (size.endsWith("PB")) {
                return Long.parseLong(size.substring(0, size.length() - 2)) * 1024L * 1024L * 1024L * 1024L * 1024L;
            } else {
                return Long.parseLong(size);
            }
        } catch (NumberFormatException e) {
            return 0L;
        }
    }

    private List<Map<String, Object>> extractDocuments(SearchResponse response) {
        return Arrays.stream(response.getHits().getHits())
            .map(hit -> {
                Map<String, Object> doc = hit.getSourceAsMap();
                doc.put("_id", hit.getId());
                doc.put("_score", hit.getScore());
                return doc;
            })
            .collect(Collectors.toList());
    }
}
