package it.anticorruzione.dev.documentmanager.service.impl;

import it.anticorruzione.dev.documentmanager.service.ElasticsearchIndexService;
import it.anticorruzione.dev.documentmanager.service.IndexMetadataService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class IndexMetadataServiceImpl implements IndexMetadataService {
    
    private final ElasticsearchIndexService elasticsearchIndexService;
    
    @Override
    public IndexMetadata getIndexMetadata(String indexName) {
        log.info("Recupero metadati per indice: {}", indexName);
        
        IndexMetadata metadata = new IndexMetadata();
        metadata.setIndexName(indexName);
        
        try {
            // Determina il tipo di indice
            IndexType type = detectIndexType(indexName);
            metadata.setType(type);
            
            // Recupera i campi disponibili
            List<String> availableFields = elasticsearchIndexService.getIndexFields(indexName);
            metadata.setAvailableFields(availableFields);
            
            // Recupera i campi suggeriti
            metadata.setSuggestedDisplayFields(getSuggestedDisplayFields(indexName));
            metadata.setSuggestedEditableFields(getSuggestedEditableFields(indexName));
            
            // Recupera il mapping raw
            Map<String, Object> mapping = elasticsearchIndexService.getIndexMapping(indexName);
            metadata.setRawMapping(mapping);
            
            // TODO: Implementare recupero statistiche reali
            metadata.setDocumentCount(0);
            metadata.setSizeInBytes(0);
            
        } catch (Exception e) {
            log.error("Errore nel recupero dei metadati per indice {}: {}", indexName, e.getMessage());
            metadata.setType(IndexType.UNKNOWN);
        }
        
        return metadata;
    }
    
    @Override
    public IndexType detectIndexType(String indexName) {
        String lowerName = indexName.toLowerCase();
        
        if (lowerName.contains("rag") || lowerName.contains("chunk") || lowerName.contains("embedding")) {
            return IndexType.RAG_CHUNK;
        } else if (lowerName.contains("nav") || lowerName.contains("tree") || lowerName.contains("menu")) {
            return IndexType.NAVIGATION_TREE;
        } else if (lowerName.contains("doc") || lowerName.contains("library") || lowerName.contains("repository")) {
            return IndexType.DOCUMENT_LIBRARY;
        } else {
            return IndexType.UNKNOWN;
        }
    }
    
    @Override
    public List<String> getSuggestedDisplayFields(String indexName) {
        IndexType type = detectIndexType(indexName);
        List<String> suggestedFields = new ArrayList<>();
        
        switch (type) {
            case RAG_CHUNK:
                suggestedFields.addAll(Arrays.asList(
                    "content", "title", "url", "type", "source", "page_number", "chunk_index"
                ));
                break;
                
            case NAVIGATION_TREE:
                suggestedFields.addAll(Arrays.asList(
                    "title", "url", "description", "type", "node_kind", "parent_id", "order_index"
                ));
                break;
                
            case DOCUMENT_LIBRARY:
                suggestedFields.addAll(Arrays.asList(
                    "title", "description", "author", "category", "created_date", "file_size", "mime_type"
                ));
                break;
                
            case UNKNOWN:
            default:
                // Campi comuni per indici sconosciuti
                suggestedFields.addAll(Arrays.asList(
                    "title", "name", "description", "type", "created_at", "updated_at"
                ));
                break;
        }
        
        // Filtra i campi che effettivamente esistono nell'indice
        List<String> availableFields = elasticsearchIndexService.getIndexFields(indexName);
        return suggestedFields.stream()
                .filter(availableFields::contains)
                .limit(8) // Massimo 8 campi per UI leggibile
                .collect(Collectors.toList());
    }
    
    @Override
    public List<String> getSuggestedEditableFields(String indexName) {
        IndexType type = detectIndexType(indexName);
        List<String> editableFields = new ArrayList<>();
        
        switch (type) {
            case RAG_CHUNK:
                editableFields.addAll(Arrays.asList(
                    "title", "description", "tags", "category"
                ));
                break;
                
            case NAVIGATION_TREE:
                editableFields.addAll(Arrays.asList(
                    "title", "description", "url", "order_index", "visible", "tags"
                ));
                break;
                
            case DOCUMENT_LIBRARY:
                editableFields.addAll(Arrays.asList(
                    "title", "description", "category", "tags", "access_level"
                ));
                break;
                
            case UNKNOWN:
            default:
                // Campi comuni editabili
                editableFields.addAll(Arrays.asList(
                    "title", "description", "category", "tags"
                ));
                break;
        }
        
        // Filtra i campi che effettivamente esistono nell'indice
        List<String> availableFields = elasticsearchIndexService.getIndexFields(indexName);
        return editableFields.stream()
                .filter(availableFields::contains)
                .collect(Collectors.toList());
    }
}