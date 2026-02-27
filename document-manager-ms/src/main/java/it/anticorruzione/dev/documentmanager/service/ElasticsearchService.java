package it.anticorruzione.dev.documentmanager.service;

import it.anticorruzione.dev.documentmanager.dto.DocumentoDTO;
import it.anticorruzione.dev.documentmanager.elasticsearch.DocumentoElasticsearch;

import java.util.List;

public interface ElasticsearchService {

    void indexDocumento(DocumentoDTO documento);

    void deleteDocumento(Long id);

    List<DocumentoElasticsearch> searchFullText(String query);

    List<DocumentoElasticsearch> searchByTitolo(String titolo);

    List<DocumentoElasticsearch> searchByDescrizione(String descrizione);

    List<DocumentoElasticsearch> searchByAutore(String autore);

    List<DocumentoElasticsearch> searchByCategoria(String categoria);

    List<DocumentoElasticsearch> searchByStato(String stato);

    List<DocumentoElasticsearch> searchByTitoloAndCategoria(String titolo, String categoria);

    void reindexAll(List<DocumentoDTO> documenti);
}
