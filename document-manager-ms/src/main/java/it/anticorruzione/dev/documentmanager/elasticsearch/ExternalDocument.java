package it.anticorruzione.dev.documentmanager.elasticsearch;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.HashMap;
import java.util.Map;

/**
 * Modello completamente dinamico per documenti da qualsiasi indice Elasticsearch.
 * L'ID del documento ES viene conservato separatamente; tutti gli altri campi
 * (indipendentemente dallo schema dell'indice) sono contenuti nella mappa {@code fields}.
 * Questo permette di lavorare con indici aventi schemi diversi (transparency-tree,
 * transparency-nav, rag-chunks, ecc.) senza mapping hardcoded.
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ExternalDocument {

    /** ID del documento Elasticsearch (_id) */
    private String id;

    /**
     * Tutti i campi sorgente del documento ES, conservati nella struttura originale.
     * Es: { "title": "...", "url": "...", "depth": 2, "type": "file", ... }
     */
    @Builder.Default
    private Map<String, Object> fields = new HashMap<>();

    /**
     * Recupera il valore di un campo
     */
    public Object getFieldValue(String key) {
        return fields != null ? fields.get(key) : null;
    }

    /**
     * Imposta il valore di un campo
     */
    public void setFieldValue(String key, Object value) {
        if (fields == null) {
            fields = new HashMap<>();
        }
        fields.put(key, value);
    }

    /**
     * Verifica se un campo esiste
     */
    public boolean hasField(String key) {
        return fields != null && fields.containsKey(key);
    }
}
