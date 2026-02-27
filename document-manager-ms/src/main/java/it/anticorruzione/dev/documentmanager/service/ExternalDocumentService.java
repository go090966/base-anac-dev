package it.anticorruzione.dev.documentmanager.service;

import it.anticorruzione.dev.documentmanager.elasticsearch.ExternalDocument;

import java.util.List;
import java.util.Map;

public interface ExternalDocumentService {

    List<ExternalDocument> findAll();

    /**
     * Recupera tutti i documenti dall'indice specificato. Se indexName è null o vuoto usa l'indice configurato di default.
     */
    List<ExternalDocument> findAll(String indexName);

    ExternalDocument findById(String id);

    ExternalDocument findById(String indexName, String id);

    List<ExternalDocument> searchFullText(String query);

    List<ExternalDocument> searchFullText(String indexName, String query);

    List<ExternalDocument> findByTitolo(String titolo);

    List<ExternalDocument> findByTitolo(String indexName, String titolo);

    List<ExternalDocument> findByAutore(String autore);

    List<ExternalDocument> findByAutore(String indexName, String autore);

    List<ExternalDocument> findByCategoria(String categoria);

    List<ExternalDocument> findByCategoria(String indexName, String categoria);

    List<ExternalDocument> findByStato(String stato);

    List<ExternalDocument> findByStato(String indexName, String stato);

    List<ExternalDocument> findByTag(String tag);

    List<ExternalDocument> findByTag(String indexName, String tag);

    /**
     * Aggiorna i metadati di un documento esistente
     */
    ExternalDocument updateMetadata(String id, Map<String, Object> metadata);

    /**
     * Aggiorna i metadati di un documento nell'indice specificato
     */
    ExternalDocument updateMetadata(String indexName, String id, Map<String, Object> metadata);

    /**
     * Recupera la lista dei campi modificabili configurati (per l'indice default o quello specificato)
     */
    List<String> getEditableFields();

    List<String> getEditableFields(String indexName);

    /**
     * Recupera la lista dei campi da visualizzare (per l'indice default o quello specificato)
     */
    List<String> getDisplayFields();

    List<String> getDisplayFields(String indexName);
}
