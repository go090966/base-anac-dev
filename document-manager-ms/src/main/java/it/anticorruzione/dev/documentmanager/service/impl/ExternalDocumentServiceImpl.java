package it.anticorruzione.dev.documentmanager.service.impl;

import com.fasterxml.jackson.databind.ObjectMapper;
import it.anticorruzione.dev.documentmanager.elasticsearch.ExternalDocument;
import it.anticorruzione.dev.documentmanager.service.ExternalDocumentService;
import it.anticorruzione.dev.documentmanager.service.ElasticsearchIndexService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.elasticsearch.action.get.GetRequest;
import org.elasticsearch.action.get.GetResponse;
import org.elasticsearch.action.index.IndexRequest;
import org.elasticsearch.action.search.SearchRequest;
import org.elasticsearch.action.search.SearchResponse;
import org.elasticsearch.client.RequestOptions;
import org.elasticsearch.client.RestHighLevelClient;
import org.elasticsearch.index.query.BoolQueryBuilder;
import org.elasticsearch.index.query.QueryBuilders;
import org.elasticsearch.search.SearchHit;
import org.elasticsearch.search.builder.SearchSourceBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import javax.annotation.PostConstruct;
import java.io.IOException;
import java.util.*;
import java.util.stream.Collectors;

/**
 * Implementazione completamente dinamica del servizio per documenti esterni da Elasticsearch.
 * Funziona con qualsiasi schema di indice: tutti i campi vengono trasportati nella mappa
 * {@code fields} di {@link ExternalDocument}, senza mapping hardcoded di nomi campo.
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class ExternalDocumentServiceImpl implements ExternalDocumentService {

    private final RestHighLevelClient client;
    private final ObjectMapper objectMapper;
    private final ElasticsearchIndexService elasticsearchIndexService;

    @Value("${elasticsearch.external.index.name:transparency-tree}")
    private String externalIndexName;

    @Value("${elasticsearch.external.index.editable-fields:}")
    private String editableFieldsConfig;

    @Value("${elasticsearch.external.index.display-fields:}")
    private String displayFieldsConfig;

    private List<String> configuredEditableFields;
    private List<String> configuredDisplayFields;

    @PostConstruct
    public void init() {
        configuredEditableFields = parseFieldList(editableFieldsConfig);
        configuredDisplayFields = parseFieldList(displayFieldsConfig);
        log.info("External index configuration - Default index: {}", externalIndexName);
        log.info("External index configuration - Configured editable fields: {}", configuredEditableFields);
        log.info("External index configuration - Configured display fields: {}", configuredDisplayFields);
    }

    private List<String> parseFieldList(String config) {
        if (config == null || config.isBlank()) {
            return Collections.emptyList();
        }
        return Arrays.stream(config.split(","))
                .map(String::trim)
                .filter(s -> !s.isEmpty())
                .collect(Collectors.toList());
    }

    private String resolveIndex(String indexName) {
        return (indexName != null && !indexName.isBlank()) ? indexName : externalIndexName;
    }

    // ───────── FIND ALL ─────────

    @Override
    public List<ExternalDocument> findAll() {
        return findAll(null);
    }

    @Override
    public List<ExternalDocument> findAll(String indexName) {
        String index = resolveIndex(indexName);
        log.info("Recupero tutti i documenti dall'indice: {}", index);
        try {
            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            sourceBuilder.query(QueryBuilders.matchAllQuery());
            sourceBuilder.size(50); // Limitato per evitare blocchi del browser

            SearchRequest searchRequest = new SearchRequest(index);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante il recupero dei documenti dall'indice {}: {}", index, e.getMessage());
            return new ArrayList<>();
        }
    }

    // ───────── FIND BY ID ─────────

    @Override
    public ExternalDocument findById(String id) {
        return findById(null, id);
    }

    @Override
    public ExternalDocument findById(String indexName, String id) {
        String index = resolveIndex(indexName);
        log.info("Recupero documento esterno con id: {} dall'indice: {}", id, index);
        try {
            GetRequest request = new GetRequest(index, id);
            GetResponse response = client.get(request, RequestOptions.DEFAULT);

            if (response.isExists()) {
                return convertToExternalDocument(response.getSourceAsMap(), id);
            } else {
                throw new RuntimeException("Documento non trovato con id: " + id);
            }
        } catch (IOException e) {
            log.error("Errore durante il recupero del documento {}: {}", id, e.getMessage());
            throw new RuntimeException("Errore di connessione a Elasticsearch", e);
        }
    }

    // ───────── SEARCH FULL-TEXT ─────────

    @Override
    public List<ExternalDocument> searchFullText(String query) {
        return searchFullText(null, query);
    }

    @Override
    public List<ExternalDocument> searchFullText(String indexName, String query) {
        String index = resolveIndex(indexName);
        log.info("Ricerca full-text su indice {}: {}", index, query);
        try {
            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            
            // Determina il tipo di ricerca in base all'indice
            if (index.contains("rag") || index.contains("chunk")) {
                // Per indici RAG/chunk, cerca nei campi content/testo
                BoolQueryBuilder boolQuery = QueryBuilders.boolQuery()
                    .should(QueryBuilders.matchQuery("content", query))
                    .should(QueryBuilders.matchQuery("text", query))
                    .should(QueryBuilders.queryStringQuery("*" + query + "*").analyzeWildcard(true))
                    .minimumShouldMatch(1);
                sourceBuilder.query(boolQuery);
            } else if (index.contains("nav") || index.contains("tree")) {
                // Per indici navigazionali, cerca nei campi title/url/meta
                BoolQueryBuilder boolQuery = QueryBuilders.boolQuery()
                    .should(QueryBuilders.matchQuery("title", query))
                    .should(QueryBuilders.matchQuery("url", query))
                    .should(QueryBuilders.matchQuery("description", query))
                    .should(QueryBuilders.queryStringQuery("*" + query + "*").analyzeWildcard(true))
                    .minimumShouldMatch(1);
                sourceBuilder.query(boolQuery);
            } else {
                // Ricerca generica su tutti i campi text dell'indice
                sourceBuilder.query(QueryBuilders.queryStringQuery("*" + query + "*")
                        .analyzeWildcard(true)
                        .defaultOperator(org.elasticsearch.index.query.Operator.OR));
            }

            sourceBuilder.size(100); // Limita i risultati per performance
            SearchRequest searchRequest = new SearchRequest(index);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca full-text: {}", e.getMessage());
            return new ArrayList<>();
        }
    }

    // ───────── SEARCH BY FIELD (generico) ─────────

    private List<ExternalDocument> searchByField(String indexName, String fieldName, String value) {
        String index = resolveIndex(indexName);
        try {
            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            BoolQueryBuilder q = QueryBuilders.boolQuery();
            // Prova sia il campo text sia il sotto-campo .keyword
            q.should(QueryBuilders.matchQuery(fieldName, value));
            q.should(QueryBuilders.termQuery(fieldName + ".keyword", value));
            q.minimumShouldMatch(1);
            sourceBuilder.query(q);

            SearchRequest searchRequest = new SearchRequest(index);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca per campo {} = {}: {}", fieldName, value, e.getMessage());
            return new ArrayList<>();
        }
    }

    // ───────── FIND BY TITOLO → cerca su 'title' (campo reale negli indici pt-porting) ─────────

    @Override
    public List<ExternalDocument> findByTitolo(String titolo) {
        return findByTitolo(null, titolo);
    }

    @Override
    public List<ExternalDocument> findByTitolo(String indexName, String titolo) {
        return searchByField(indexName, "title", titolo);
    }

    // ───────── FIND BY AUTORE → cerca su 'author' ─────────

    @Override
    public List<ExternalDocument> findByAutore(String autore) {
        return findByAutore(null, autore);
    }

    @Override
    public List<ExternalDocument> findByAutore(String indexName, String autore) {
        return searchByField(indexName, "author", autore);
    }

    // ───────── FIND BY CATEGORIA → cerca su 'type' (mapping più vicino nei dati reali) ─────────

    @Override
    public List<ExternalDocument> findByCategoria(String categoria) {
        return findByCategoria(null, categoria);
    }

    @Override
    public List<ExternalDocument> findByCategoria(String indexName, String categoria) {
        return searchByField(indexName, "type", categoria);
    }

    // ───────── FIND BY STATO → cerca su 'node_kind' dove disponibile, altrimenti 'type' ─────────

    @Override
    public List<ExternalDocument> findByStato(String stato) {
        return findByStato(null, stato);
    }

    @Override
    public List<ExternalDocument> findByStato(String indexName, String stato) {
        return searchByField(indexName, "node_kind", stato);
    }

    // ───────── FIND BY TAG ─────────

    @Override
    public List<ExternalDocument> findByTag(String tag) {
        return findByTag(null, tag);
    }

    @Override
    public List<ExternalDocument> findByTag(String indexName, String tag) {
        return searchByField(indexName, "tags", tag);
    }

    // ───────── UPDATE METADATA ─────────

    @Override
    public ExternalDocument updateMetadata(String id, Map<String, Object> metadata) {
        return updateMetadata(null, id, metadata);
    }

    @Override
    public ExternalDocument updateMetadata(String indexName, String id, Map<String, Object> metadata) {
        String index = resolveIndex(indexName);
        log.info("Aggiornamento metadati per documento {} nell'indice {}: {}", id, index, metadata);

        ExternalDocument document = findById(index, id);

        // Aggiorna solo i campi consentiti (editable)
        List<String> allowedFields = getEditableFields(index);
        for (Map.Entry<String, Object> entry : metadata.entrySet()) {
            String field = entry.getKey();
            if (allowedFields.contains(field)) {
                document.setFieldValue(field, entry.getValue());
            } else {
                log.warn("Campo '{}' non modificabile, ignorato", field);
            }
        }

        // Salva il documento aggiornato
        try {
            Map<String, Object> jsonMap = document.getFields();
            IndexRequest request = new IndexRequest(index).id(id).source(jsonMap);
            client.index(request, RequestOptions.DEFAULT);
            return document;
        } catch (Exception e) {
            log.error("Errore durante l'aggiornamento dei metadati: {}", e.getMessage());
            throw new RuntimeException("Errore durante il salvataggio", e);
        }
    }

    // ───────── EDITABLE / DISPLAY FIELDS ─────────

    @Override
    public List<String> getEditableFields() {
        return getEditableFields(null);
    }

    @Override
    public List<String> getEditableFields(String indexName) {
        // Se ci sono campi configurati esplicitamente e l'indice è il default, usali
        if (!configuredEditableFields.isEmpty()
                && (indexName == null || indexName.isBlank() || externalIndexName.equals(indexName))) {
            return configuredEditableFields;
        }
        // Altrimenti, ricava i campi dall'index mapping ES (tutti sono editabili)
        String index = resolveIndex(indexName);
        if (!elasticsearchIndexService.indexExists(index)) {
            return configuredEditableFields.isEmpty() ? Collections.emptyList() : configuredEditableFields;
        }
        List<String> fields = elasticsearchIndexService.getIndexFields(index);
        return fields.stream()
                .filter(f -> !f.startsWith("_"))
                .filter(f -> !f.equals("embedding")) // escludi vettori densi
                .collect(Collectors.toList());
    }

    @Override
    public List<String> getDisplayFields() {
        return getDisplayFields(null);
    }

    @Override
    public List<String> getDisplayFields(String indexName) {
        if (!configuredDisplayFields.isEmpty()
                && (indexName == null || indexName.isBlank() || externalIndexName.equals(indexName))) {
            return configuredDisplayFields;
        }
        String index = resolveIndex(indexName);
        if (!elasticsearchIndexService.indexExists(index)) {
            return configuredDisplayFields.isEmpty() ? Collections.emptyList() : configuredDisplayFields;
        }
        
        List<String> allFields = elasticsearchIndexService.getIndexFields(index);
        List<String> filteredFields = allFields.stream()
                .filter(f -> !f.startsWith("_"))
                .filter(f -> !f.equals("embedding")) // escludi vettori densi
                .collect(Collectors.toList());
        
        // Ordina i campi per importanza in base al tipo di indice
        return prioritizeFields(filteredFields, index);
    }
    
    /**
     * Ordina i campi per importanza in base al tipo di indice
     */
    private List<String> prioritizeFields(List<String> fields, String indexName) {
        List<String> prioritized = new ArrayList<>();
        List<String> remaining = new ArrayList<>(fields);
        
        if (indexName.contains("rag") || indexName.contains("chunk")) {
            // Per indici RAG: content, title, url, type sono prioritari
            addPriorityField(prioritized, remaining, "content");
            addPriorityField(prioritized, remaining, "title");
            addPriorityField(prioritized, remaining, "url");
            addPriorityField(prioritized, remaining, "type");
            addPriorityField(prioritized, remaining, "source");
        } else if (indexName.contains("nav") || indexName.contains("tree")) {
            // Per indici navigazionali: title, url, description, type sono prioritari
            addPriorityField(prioritized, remaining, "title");
            addPriorityField(prioritized, remaining, "url");
            addPriorityField(prioritized, remaining, "description");
            addPriorityField(prioritized, remaining, "type");
            addPriorityField(prioritized, remaining, "node_kind");
        } else {
            // Per altri indici: campi comuni
            addPriorityField(prioritized, remaining, "title");
            addPriorityField(prioritized, remaining, "name");
            addPriorityField(prioritized, remaining, "description");
            addPriorityField(prioritized, remaining, "type");
        }
        
        // Aggiungi i campi rimanenti
        prioritized.addAll(remaining);
        
        // Limita a 8 campi massimi per UI leggibile
        return prioritized.stream().limit(8).collect(Collectors.toList());
    }
    
    private void addPriorityField(List<String> prioritized, List<String> remaining, String fieldName) {
        if (remaining.remove(fieldName)) {
            prioritized.add(fieldName);
        }
    }

    // ───────── CONVERSIONE DINAMICA ─────────

    private List<ExternalDocument> extractResults(SearchResponse response) {
        return Arrays.stream(response.getHits().getHits())
                .map(hit -> convertToExternalDocument(hit.getSourceAsMap(), hit.getId()))
                .collect(Collectors.toList());
    }

    /**
     * Conversione completamente dinamica: tutti i campi del documento ES
     * vengono inseriti nella mappa {@code fields} senza mapping hardcoded.
     */
    private ExternalDocument convertToExternalDocument(Map<String, Object> source, String id) {
        ExternalDocument doc = new ExternalDocument();
        doc.setId(id);
        // Copia tutti i campi sorgente così come sono
        doc.setFields(new HashMap<>(source));
        return doc;
    }
}
