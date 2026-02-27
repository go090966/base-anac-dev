package it.anticorruzione.dev.documentmanager.service.impl;

import com.fasterxml.jackson.databind.ObjectMapper;
import it.anticorruzione.dev.documentmanager.dto.DocumentoDTO;
import it.anticorruzione.dev.documentmanager.elasticsearch.DocumentoElasticsearch;
import it.anticorruzione.dev.documentmanager.service.ElasticsearchService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.elasticsearch.action.delete.DeleteRequest;
import org.elasticsearch.action.index.IndexRequest;
import org.elasticsearch.action.search.SearchRequest;
import org.elasticsearch.action.search.SearchResponse;
import org.elasticsearch.client.RequestOptions;
import org.elasticsearch.client.RestHighLevelClient;
import org.elasticsearch.client.indices.CreateIndexRequest;
import org.elasticsearch.client.indices.GetIndexRequest;
import org.elasticsearch.index.query.BoolQueryBuilder;
import org.elasticsearch.index.query.MultiMatchQueryBuilder;
import org.elasticsearch.index.query.QueryBuilders;
import org.elasticsearch.search.builder.SearchSourceBuilder;
import org.springframework.stereotype.Service;

import javax.annotation.PostConstruct;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * Implementazione del servizio Elasticsearch usando REST High Level Client.
 * Compatibile con Elasticsearch 8.x in modalità non sicura.
 * NOTA: Non usa Spring Data Elasticsearch per evitare incompatibilità.
 */
@Service
@RequiredArgsConstructor
@Slf4j
public class ElasticsearchServiceImpl implements ElasticsearchService {

    private final RestHighLevelClient client;
    private final ObjectMapper objectMapper;

    @org.springframework.beans.factory.annotation.Value("${elasticsearch.auto-create-index:false}")
    private boolean autoCreateIndex;

    private static final String INDEX_NAME = "documenti";

    @PostConstruct
    public void init() {
        if (!autoCreateIndex) {
            log.info("Creazione automatica indice '{}' disabilitata (elasticsearch.auto-create-index=false)", INDEX_NAME);
            return;
        }
        try {
            // Verifica se l'indice esiste, altrimenti crealo
            GetIndexRequest getIndexRequest = new GetIndexRequest(INDEX_NAME);
            boolean exists = client.indices().exists(getIndexRequest, RequestOptions.DEFAULT);
            if (!exists) {
                CreateIndexRequest createIndexRequest = new CreateIndexRequest(INDEX_NAME);
                client.indices().create(createIndexRequest, RequestOptions.DEFAULT);
                log.info("Indice Elasticsearch '{}' creato con successo", INDEX_NAME);
            }
        } catch (IOException e) {
            log.warn("Impossibile verificare/creare l'indice Elasticsearch: {}", e.getMessage());
        }
    }

    @Override
    public void indexDocumento(DocumentoDTO documento) {
        try {
            log.info("Indicizzazione documento su Elasticsearch: {}", documento.getId());
            DocumentoElasticsearch entity = convertToEntity(documento);

            // Converte l'entity in Map per evitare problemi con XContentType
            Map<String, Object> jsonMap = objectMapper.convertValue(entity, Map.class);

            IndexRequest request = new IndexRequest(INDEX_NAME)
                    .id(String.valueOf(entity.getId()))
                    .source(jsonMap);

            client.index(request, RequestOptions.DEFAULT);
            log.debug("Documento {} indicizzato con successo", documento.getId());
        } catch (Exception e) {
            log.error("Errore durante l'indicizzazione del documento {}: {}", documento.getId(), e.getMessage());
            throw new RuntimeException("Errore indicizzazione documento", e);
        }
    }

    @Override
    public void deleteDocumento(Long id) {
        try {
            log.info("Eliminazione documento da Elasticsearch: {}", id);
            DeleteRequest request = new DeleteRequest(INDEX_NAME, String.valueOf(id));
            client.delete(request, RequestOptions.DEFAULT);
            log.debug("Documento {} eliminato da Elasticsearch", id);
        } catch (Exception e) {
            log.error("Errore durante l'eliminazione del documento {}: {}", id, e.getMessage());
            throw new RuntimeException("Errore eliminazione documento", e);
        }
    }

    @Override
    public List<DocumentoElasticsearch> searchFullText(String query) {
        try {
            log.info("Ricerca full-text su Elasticsearch: {}", query);

            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            MultiMatchQueryBuilder multiMatchQuery = QueryBuilders
                    .multiMatchQuery(query, "titolo^3", "descrizione^2", "autore", "categoria")
                    .fuzziness("AUTO");
            sourceBuilder.query(multiMatchQuery);

            SearchRequest searchRequest = new SearchRequest(INDEX_NAME);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca full-text: {}", e.getMessage());
            return new ArrayList<>();
        }
    }

    @Override
    public List<DocumentoElasticsearch> searchByTitolo(String titolo) {
        try {
            log.info("Ricerca per titolo su Elasticsearch: {}", titolo);

            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            sourceBuilder.query(QueryBuilders.matchQuery("titolo", titolo));

            SearchRequest searchRequest = new SearchRequest(INDEX_NAME);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca per titolo: {}", e.getMessage());
            return new ArrayList<>();
        }
    }

    @Override
    public List<DocumentoElasticsearch> searchByDescrizione(String descrizione) {
        try {
            log.info("Ricerca per descrizione su Elasticsearch: {}", descrizione);

            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            sourceBuilder.query(QueryBuilders.matchQuery("descrizione", descrizione));

            SearchRequest searchRequest = new SearchRequest(INDEX_NAME);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca per descrizione: {}", e.getMessage());
            return new ArrayList<>();
        }
    }

    @Override
    public List<DocumentoElasticsearch> searchByAutore(String autore) {
        try {
            log.info("Ricerca per autore su Elasticsearch: {}", autore);

            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            sourceBuilder.query(QueryBuilders.termQuery("autore.keyword", autore));

            SearchRequest searchRequest = new SearchRequest(INDEX_NAME);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca per autore: {}", e.getMessage());
            return new ArrayList<>();
        }
    }

    @Override
    public List<DocumentoElasticsearch> searchByCategoria(String categoria) {
        try {
            log.info("Ricerca per categoria su Elasticsearch: {}", categoria);

            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            sourceBuilder.query(QueryBuilders.termQuery("categoria.keyword", categoria));

            SearchRequest searchRequest = new SearchRequest(INDEX_NAME);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca per categoria: {}", e.getMessage());
            return new ArrayList<>();
        }
    }

    @Override
    public List<DocumentoElasticsearch> searchByStato(String stato) {
        try {
            log.info("Ricerca per stato su Elasticsearch: {}", stato);

            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            sourceBuilder.query(QueryBuilders.termQuery("stato.keyword", stato));

            SearchRequest searchRequest = new SearchRequest(INDEX_NAME);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca per stato: {}", e.getMessage());
            return new ArrayList<>();
        }
    }

    @Override
    public List<DocumentoElasticsearch> searchByTitoloAndCategoria(String titolo, String categoria) {
        try {
            log.info("Ricerca per titolo e categoria su Elasticsearch: {} - {}", titolo, categoria);

            BoolQueryBuilder boolQuery = QueryBuilders.boolQuery()
                    .must(QueryBuilders.matchQuery("titolo", titolo))
                    .must(QueryBuilders.termQuery("categoria.keyword", categoria));

            SearchSourceBuilder sourceBuilder = new SearchSourceBuilder();
            sourceBuilder.query(boolQuery);

            SearchRequest searchRequest = new SearchRequest(INDEX_NAME);
            searchRequest.source(sourceBuilder);

            SearchResponse response = client.search(searchRequest, RequestOptions.DEFAULT);
            return extractResults(response);
        } catch (Exception e) {
            log.error("Errore durante la ricerca avanzata: {}", e.getMessage());
            return new ArrayList<>();
        }
    }

    @Override
    public void reindexAll(List<DocumentoDTO> documenti) {
        log.info("Reindicizzazione di {} documenti su Elasticsearch", documenti.size());

        // Cancella tutti i documenti esistenti usando delete by query
        try {
            org.elasticsearch.index.reindex.DeleteByQueryRequest deleteRequest =
                    new org.elasticsearch.index.reindex.DeleteByQueryRequest(INDEX_NAME);
            deleteRequest.setQuery(QueryBuilders.matchAllQuery());
            client.deleteByQuery(deleteRequest, RequestOptions.DEFAULT);
        } catch (Exception e) {
            log.warn("Errore durante la cancellazione dell'indice: {}", e.getMessage());
        }

        // Indicizza tutti i documenti
        for (DocumentoDTO dto : documenti) {
            try {
                indexDocumento(dto);
            } catch (Exception e) {
                log.warn("Errore durante l'indicizzazione del documento {}: {}", dto.getId(), e.getMessage());
            }
        }

        log.info("Reindicizzazione completata");
    }

    private List<DocumentoElasticsearch> extractResults(SearchResponse response) {
        return Arrays.stream(response.getHits().getHits())
                .map(hit -> {
                    try {
                        Map<String, Object> source = hit.getSourceAsMap();
                        return objectMapper.convertValue(source, DocumentoElasticsearch.class);
                    } catch (Exception e) {
                        log.error("Errore durante la conversione del risultato: {}", e.getMessage());
                        return null;
                    }
                })
                .filter(doc -> doc != null)
                .collect(Collectors.toList());
    }

    private DocumentoElasticsearch convertToEntity(DocumentoDTO dto) {
        return DocumentoElasticsearch.builder()
                .id(dto.getId())
                .titolo(dto.getTitolo())
                .descrizione(dto.getDescrizione())
                .nomeFile(dto.getNomeFile())
                .tipoFile(dto.getTipoFile())
                .dimensioneBytes(dto.getDimensioneBytes())
                .contentType(dto.getContentType())
                .autore(dto.getAutore())
                .categoria(dto.getCategoria())
                .stato(dto.getStato())
                .versione(dto.getVersione())
                .dataCreazione(dto.getDataCreazione())
                .dataModifica(dto.getDataModifica())
                .dataPubblicazione(dto.getDataPubblicazione())
                .build();
    }
}
