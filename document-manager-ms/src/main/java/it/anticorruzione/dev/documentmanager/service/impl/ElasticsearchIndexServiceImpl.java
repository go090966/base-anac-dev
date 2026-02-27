package it.anticorruzione.dev.documentmanager.service.impl;

import it.anticorruzione.dev.documentmanager.service.ElasticsearchIndexService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.elasticsearch.client.RequestOptions;
import org.elasticsearch.client.RestHighLevelClient;
import org.elasticsearch.client.indices.GetIndexRequest;
import org.elasticsearch.client.indices.GetIndexResponse;
import org.elasticsearch.client.indices.GetMappingsRequest;
import org.elasticsearch.client.indices.GetMappingsResponse;
import org.elasticsearch.cluster.metadata.MappingMetadata;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class ElasticsearchIndexServiceImpl implements ElasticsearchIndexService {

    private final RestHighLevelClient elasticsearchClient;

    @Override
    public List<String> getAllIndices() {
        log.info("Recupero lista indici Elasticsearch");
        try {
            GetIndexRequest request = new GetIndexRequest("*");
            GetIndexResponse response = elasticsearchClient.indices().get(request, RequestOptions.DEFAULT);
            
            return Arrays.stream(response.getIndices())
                    .filter(index -> !index.startsWith(".")) // Esclude indici di sistema
                    .sorted()
                    .collect(Collectors.toList());
        } catch (IOException e) {
            log.error("Errore nel recupero degli indici: {}", e.getMessage());
            throw new RuntimeException("Errore nel recupero degli indici Elasticsearch", e);
        }
    }

    @Override
    public Map<String, Object> getIndexMapping(String indexName) {
        log.info("Recupero mapping per indice: {}", indexName);
        try {
            GetMappingsRequest request = new GetMappingsRequest().indices(indexName);
            GetMappingsResponse response = elasticsearchClient.indices().getMapping(request, RequestOptions.DEFAULT);
            
            MappingMetadata mappingMetadata = response.mappings().get(indexName);
            if (mappingMetadata != null) {
                return mappingMetadata.sourceAsMap();
            }
            return new HashMap<>();
        } catch (IOException e) {
            log.error("Errore nel recupero del mapping: {}", e.getMessage());
            throw new RuntimeException("Errore nel recupero del mapping", e);
        }
    }

    @Override
    public List<String> getIndexFields(String indexName) {
        log.info("Recupero campi per indice: {}", indexName);
        Map<String, Object> mapping = getIndexMapping(indexName);
        List<String> fields = new ArrayList<>();
        
        extractFields(mapping, "", fields);
        return fields.stream().sorted().collect(Collectors.toList());
    }

    @SuppressWarnings("unchecked")
    private void extractFields(Map<String, Object> mapping, String parentPath, List<String> fields) {
        if (mapping == null) return;
        
        Map<String, Object> properties = (Map<String, Object>) mapping.get("properties");
        if (properties == null) return;
        
        for (Map.Entry<String, Object> entry : properties.entrySet()) {
            String fieldName = entry.getKey();
            String fullPath = parentPath.isEmpty() ? fieldName : parentPath + "." + fieldName;
            
            Map<String, Object> fieldMapping = (Map<String, Object>) entry.getValue();
            if (fieldMapping != null) {
                // Se è un campo semplice (ha type), aggiungilo
                if (fieldMapping.containsKey("type")) {
                    fields.add(fullPath);
                }
                // Se ha properties annidate, esplorale ricorsivamente
                if (fieldMapping.containsKey("properties")) {
                    extractFields(fieldMapping, fullPath, fields);
                }
            }
        }
    }

    @Override
    public boolean indexExists(String indexName) {
        log.info("Verifica esistenza indice: {}", indexName);
        try {
            GetIndexRequest request = new GetIndexRequest(indexName);
            return elasticsearchClient.indices().exists(request, RequestOptions.DEFAULT);
        } catch (IOException e) {
            log.error("Errore nella verifica dell'indice: {}", e.getMessage());
            return false;
        }
    }
}
