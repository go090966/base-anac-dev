package it.anticorruzione.dev.documentmanager.controller;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import it.anticorruzione.dev.documentmanager.dto.ApiResponse;
import it.anticorruzione.dev.documentmanager.dto.DocumentoDTO;
import it.anticorruzione.dev.documentmanager.elasticsearch.DocumentoElasticsearch;
import it.anticorruzione.dev.documentmanager.service.DocumentoService;
import it.anticorruzione.dev.documentmanager.service.ElasticsearchService;
import it.anticorruzione.dev.documentmanager.service.ElasticsearchIndexService;
import it.anticorruzione.dev.documentmanager.service.IndexMetadataService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/v1/elasticsearch")
@RequiredArgsConstructor
@Tag(name = "Elasticsearch Management", description = "API per la gestione e ricerca in Elasticsearch")
public class ElasticsearchController {

    private final ElasticsearchService elasticsearchService;
    private final DocumentoService documentoService;
    private final ElasticsearchIndexService elasticsearchIndexService;
    private final IndexMetadataService indexMetadataService;

    @GetMapping("/fulltext")
    @Operation(summary = "Ricerca full-text su tutti i campi")
    public ResponseEntity<ApiResponse<List<DocumentoElasticsearch>>> searchFullText(
            @RequestParam String query) {
        List<DocumentoElasticsearch> results = elasticsearchService.searchFullText(query);
        return ResponseEntity.ok(ApiResponse.success(results, 
                "Trovati " + results.size() + " risultati"));
    }

    @GetMapping("/titolo")
    @Operation(summary = "Ricerca per titolo")
    public ResponseEntity<ApiResponse<List<DocumentoElasticsearch>>> searchByTitolo(
            @RequestParam String titolo) {
        List<DocumentoElasticsearch> results = elasticsearchService.searchByTitolo(titolo);
        return ResponseEntity.ok(ApiResponse.success(results, 
                "Trovati " + results.size() + " risultati"));
    }

    @GetMapping("/descrizione")
    @Operation(summary = "Ricerca per descrizione")
    public ResponseEntity<ApiResponse<List<DocumentoElasticsearch>>> searchByDescrizione(
            @RequestParam String descrizione) {
        List<DocumentoElasticsearch> results = elasticsearchService.searchByDescrizione(descrizione);
        return ResponseEntity.ok(ApiResponse.success(results, 
                "Trovati " + results.size() + " risultati"));
    }

    @GetMapping("/autore/{autore}")
    @Operation(summary = "Ricerca per autore")
    public ResponseEntity<ApiResponse<List<DocumentoElasticsearch>>> searchByAutore(
            @PathVariable String autore) {
        List<DocumentoElasticsearch> results = elasticsearchService.searchByAutore(autore);
        return ResponseEntity.ok(ApiResponse.success(results, 
                "Trovati " + results.size() + " risultati"));
    }

    @GetMapping("/categoria/{categoria}")
    @Operation(summary = "Ricerca per categoria")
    public ResponseEntity<ApiResponse<List<DocumentoElasticsearch>>> searchByCategoria(
            @PathVariable String categoria) {
        List<DocumentoElasticsearch> results = elasticsearchService.searchByCategoria(categoria);
        return ResponseEntity.ok(ApiResponse.success(results, 
                "Trovati " + results.size() + " risultati"));
    }

    @GetMapping("/stato/{stato}")
    @Operation(summary = "Ricerca per stato")
    public ResponseEntity<ApiResponse<List<DocumentoElasticsearch>>> searchByStato(
            @PathVariable String stato) {
        List<DocumentoElasticsearch> results = elasticsearchService.searchByStato(stato);
        return ResponseEntity.ok(ApiResponse.success(results, 
                "Trovati " + results.size() + " risultati"));
    }

    @GetMapping("/advanced")
    @Operation(summary = "Ricerca avanzata per titolo e categoria")
    public ResponseEntity<ApiResponse<List<DocumentoElasticsearch>>> searchAdvanced(
            @RequestParam String titolo,
            @RequestParam String categoria) {
        List<DocumentoElasticsearch> results = elasticsearchService.searchByTitoloAndCategoria(titolo, categoria);
        return ResponseEntity.ok(ApiResponse.success(results, 
                "Trovati " + results.size() + " risultati"));
    }

    @PostMapping("/reindex")
    @Operation(summary = "Forza la reindicizzazione di tutti i documenti")
    public ResponseEntity<ApiResponse<String>> reindexAll() {
        List<DocumentoDTO> documenti = documentoService.findAll();
        elasticsearchService.reindexAll(documenti);
        return ResponseEntity.ok(ApiResponse.success("Reindicizzazione completata", 
                "Indicizzati " + documenti.size() + " documenti"));
    }

    @GetMapping("/indices")
    @Operation(summary = "Recupera tutti gli indici disponibili in Elasticsearch")
    public ResponseEntity<ApiResponse<List<String>>> getAllIndices() {
        List<String> indices = elasticsearchIndexService.getAllIndices();
        return ResponseEntity.ok(ApiResponse.success(indices, 
                "Trovati " + indices.size() + " indici"));
    }

    @GetMapping("/indices/{indexName}/mapping")
    @Operation(summary = "Recupera il mapping di un indice specifico")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getIndexMapping(
            @PathVariable String indexName) {
        Map<String, Object> mapping = elasticsearchIndexService.getIndexMapping(indexName);
        return ResponseEntity.ok(ApiResponse.success(mapping, "Mapping recuperato"));
    }

    @GetMapping("/indices/{indexName}/fields")
    @Operation(summary = "Recupera i campi disponibili per un indice")
    public ResponseEntity<ApiResponse<List<String>>> getIndexFields(
            @PathVariable String indexName) {
        List<String> fields = elasticsearchIndexService.getIndexFields(indexName);
        return ResponseEntity.ok(ApiResponse.success(fields, "Campi recuperati"));
    }

    @GetMapping("/indices/{indexName}/stats")
    @Operation(summary = "Recupera statistiche di un indice")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getIndexStats(
            @PathVariable String indexName) {
        // TODO: Implementare recupero statistiche indice
        Map<String, Object> stats = Map.of(
            "index_name", indexName,
            "document_count", 0,
            "size_bytes", 0
        );
        return ResponseEntity.ok(ApiResponse.success(stats, "Statistiche recuperate"));
    }

    @GetMapping("/indices/{indexName}/metadata")
    @Operation(summary = "Recupera metadati completi per un indice")
    public ResponseEntity<ApiResponse<IndexMetadataService.IndexMetadata>> getIndexMetadata(
            @PathVariable String indexName) {
        IndexMetadataService.IndexMetadata metadata = indexMetadataService.getIndexMetadata(indexName);
        return ResponseEntity.ok(ApiResponse.success(metadata, "Metadati recuperati"));
    }

    @GetMapping("/indices/{indexName}/type")
    @Operation(summary = "Determina il tipo di indice")
    public ResponseEntity<ApiResponse<IndexMetadataService.IndexType>> getIndexType(
            @PathVariable String indexName) {
        IndexMetadataService.IndexType type = indexMetadataService.detectIndexType(indexName);
        return ResponseEntity.ok(ApiResponse.success(type, "Tipo indice determinato"));
    }
}
