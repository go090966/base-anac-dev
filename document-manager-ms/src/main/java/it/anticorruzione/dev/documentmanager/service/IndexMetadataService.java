package it.anticorruzione.dev.documentmanager.service;

import java.util.List;
import java.util.Map;

public interface IndexMetadataService {
    
    /**
     * Recupera metadati completi per un indice
     */
    IndexMetadata getIndexMetadata(String indexName);
    
    /**
     * Determina il tipo di indice basandosi sul nome e sul contenuto
     */
    IndexType detectIndexType(String indexName);
    
    /**
     * Recupera campi suggeriti per la visualizzazione in base al tipo di indice
     */
    List<String> getSuggestedDisplayFields(String indexName);
    
    /**
     * Recupera campi suggeriti per la modifica in base al tipo di indice
     */
    List<String> getSuggestedEditableFields(String indexName);
    
    /**
     * Enum per i tipi di indice
     */
    enum IndexType {
        RAG_CHUNK("RAG Chunk", "Indice contenente chunk di testo per RAG"),
        NAVIGATION_TREE("Navigation Tree", "Indice gerarchico per navigazione"),
        DOCUMENT_LIBRARY("Document Library", "Libreria documenti strutturata"),
        UNKNOWN("Unknown", "Tipo di indice sconosciuto");
        
        private final String displayName;
        private final String description;
        
        IndexType(String displayName, String description) {
            this.displayName = displayName;
            this.description = description;
        }
        
        public String getDisplayName() { return displayName; }
        public String getDescription() { return description; }
    }
    
    /**
     * Classe per i metadati dell'indice
     */
    class IndexMetadata {
        private String indexName;
        private IndexType type;
        private long documentCount;
        private long sizeInBytes;
        private List<String> availableFields;
        private List<String> suggestedDisplayFields;
        private List<String> suggestedEditableFields;
        private Map<String, Object> rawMapping;
        
        // Constructors, getters, setters...
        public IndexMetadata() {}
        
        public IndexMetadata(String indexName, IndexType type) {
            this.indexName = indexName;
            this.type = type;
        }
        
        // Getters and setters
        public String getIndexName() { return indexName; }
        public void setIndexName(String indexName) { this.indexName = indexName; }
        
        public IndexType getType() { return type; }
        public void setType(IndexType type) { this.type = type; }
        
        public long getDocumentCount() { return documentCount; }
        public void setDocumentCount(long documentCount) { this.documentCount = documentCount; }
        
        public long getSizeInBytes() { return sizeInBytes; }
        public void setSizeInBytes(long sizeInBytes) { this.sizeInBytes = sizeInBytes; }
        
        public List<String> getAvailableFields() { return availableFields; }
        public void setAvailableFields(List<String> availableFields) { this.availableFields = availableFields; }
        
        public List<String> getSuggestedDisplayFields() { return suggestedDisplayFields; }
        public void setSuggestedDisplayFields(List<String> suggestedDisplayFields) { this.suggestedDisplayFields = suggestedDisplayFields; }
        
        public List<String> getSuggestedEditableFields() { return suggestedEditableFields; }
        public void setSuggestedEditableFields(List<String> suggestedEditableFields) { this.suggestedEditableFields = suggestedEditableFields; }
        
        public Map<String, Object> getRawMapping() { return rawMapping; }
        public void setRawMapping(Map<String, Object> rawMapping) { this.rawMapping = rawMapping; }
    }
}