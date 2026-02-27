package it.anticorruzione.dev.documentmanager.service;

import it.anticorruzione.dev.documentmanager.dto.ElasticsearchIndexDTO;
import it.anticorruzione.dev.documentmanager.dto.ElasticsearchSearchRequest;
import it.anticorruzione.dev.documentmanager.dto.ElasticsearchSearchResponse;

import java.util.List;
import java.util.Map;

/**
 * Servizio per gestire gli indici e i documenti di Elasticsearch
 * Permette di scegliere e interagire con i repository/indici disponibili
 */
public interface ElasticsearchRepositoryService {

    /**
     * Ottiene la lista di tutti gli indici disponibili su Elasticsearch
     * @return lista degli indici
     */
    List<ElasticsearchIndexDTO> getAllIndices();

    /**
     * Ottiene i dettagli di un indice specifico
     * @param indexName nome dell'indice
     * @return dettagli dell'indice
     */
    ElasticsearchIndexDTO getIndexDetails(String indexName);

    /**
     * Esegue una ricerca full-text su un indice specifico
     * @param request richiesta di ricerca
     * @return risultati della ricerca
     */
    ElasticsearchSearchResponse search(ElasticsearchSearchRequest request);

    /**
     * Ottiene un documento specifico per ID da un indice
     * @param indexName nome dell'indice
     * @param id ID del documento
     * @return documento trovato
     */
    Map<String, Object> getDocumentById(String indexName, String id);

    /**
     * Ottiene tutti i documenti di un indice (con paginazione)
     * @param indexName nome dell'indice
     * @param from offset
     * @param size numero di documenti
     * @return lista dei documenti
     */
    ElasticsearchSearchResponse getAllDocuments(String indexName, int from, int size);

    /**
     * Ottiene il mapping di un indice
     * @param indexName nome dell'indice
     * @return mapping dell'indice
     */
    Map<String, Object> getIndexMapping(String indexName);

    /**
     * Ottiene le impostazioni di un indice
     * @param indexName nome dell'indice
     * @return impostazioni dell'indice
     */
    Map<String, Object> getIndexSettings(String indexName);
}
