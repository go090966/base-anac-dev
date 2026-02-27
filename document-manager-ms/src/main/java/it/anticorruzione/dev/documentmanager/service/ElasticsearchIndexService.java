package it.anticorruzione.dev.documentmanager.service;

import java.util.List;
import java.util.Map;

public interface ElasticsearchIndexService {

    /**
     * Recupera la lista di tutti gli indici disponibili in Elasticsearch
     */
    List<String> getAllIndices();

    /**
     * Recupera il mapping di un indice specifico
     */
    Map<String, Object> getIndexMapping(String indexName);

    /**
     * Recupera i campi disponibili per un indice
     */
    List<String> getIndexFields(String indexName);

    /**
     * Verifica se un indice esiste
     */
    boolean indexExists(String indexName);
}
