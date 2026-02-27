package it.anticorruzione.dev.documentmanager.controller;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import it.anticorruzione.dev.documentmanager.dto.ApiResponse;
import it.anticorruzione.dev.documentmanager.dto.ElasticsearchIndexDTO;
import it.anticorruzione.dev.documentmanager.dto.ElasticsearchSearchRequest;
import it.anticorruzione.dev.documentmanager.dto.ElasticsearchSearchResponse;
import it.anticorruzione.dev.documentmanager.service.ElasticsearchRepositoryService;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/**
 * Controller per gestire gli indici e i documenti di Elasticsearch
 * Permette di scegliere e interagire con i repository/indici disponibili
 */
@RestController
@RequestMapping("/api/elasticsearch/repositories")
@RequiredArgsConstructor
@Slf4j
@Tag(name = "Elasticsearch Repository", description = "API per gestire gli indici e i documenti di Elasticsearch")
public class ElasticsearchRepositoryController {

    private final ElasticsearchRepositoryService elasticsearchRepositoryService;

    @GetMapping("/indices")
    @Operation(summary = "Ottieni tutti gli indici disponibili", description = "Restituisce la lista di tutti gli indici/repositories disponibili su Elasticsearch")
    public ResponseEntity<ApiResponse<List<ElasticsearchIndexDTO>>> getAllIndices() {
        log.info("Richiesta di ottenere tutti gli indici");
        List<ElasticsearchIndexDTO> indices = elasticsearchRepositoryService.getAllIndices();
        return ResponseEntity.ok(ApiResponse.success(indices, "Indici recuperati con successo"));
    }

    @GetMapping("/indices/{indexName}")
    @Operation(summary = "Ottieni dettagli di un indice", description = "Restituisce i dettagli di un indice specifico")
    public ResponseEntity<ApiResponse<ElasticsearchIndexDTO>> getIndexDetails(
            @Parameter(description = "Nome dell'indice") @PathVariable String indexName) {
        log.info("Richiesta di ottenere dettagli dell'indice: {}", indexName);
        ElasticsearchIndexDTO indexDetails = elasticsearchRepositoryService.getIndexDetails(indexName);
        return ResponseEntity.ok(ApiResponse.success(indexDetails, "Dettagli indice recuperati con successo"));
    }

    @GetMapping("/indices/{indexName}/mapping")
    @Operation(summary = "Ottieni il mapping di un indice", description = "Restituisce il mapping di un indice specifico")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getIndexMapping(
            @Parameter(description = "Nome dell'indice") @PathVariable String indexName) {
        log.info("Richiesta di ottenere mapping dell'indice: {}", indexName);
        Map<String, Object> mapping = elasticsearchRepositoryService.getIndexMapping(indexName);
        return ResponseEntity.ok(ApiResponse.success(mapping, "Mapping recuperato con successo"));
    }

    @GetMapping("/indices/{indexName}/settings")
    @Operation(summary = "Ottieni le impostazioni di un indice", description = "Restituisce le impostazioni di un indice specifico")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getIndexSettings(
            @Parameter(description = "Nome dell'indice") @PathVariable String indexName) {
        log.info("Richiesta di ottenere impostazioni dell'indice: {}", indexName);
        Map<String, Object> settings = elasticsearchRepositoryService.getIndexSettings(indexName);
        return ResponseEntity.ok(ApiResponse.success(settings, "Impostazioni recuperate con successo"));
    }

    @PostMapping("/search")
    @Operation(summary = "Cerca documenti in un indice", description = "Esegue una ricerca full-text o su campo specifico in un indice")
    public ResponseEntity<ApiResponse<ElasticsearchSearchResponse>> search(
            @RequestBody ElasticsearchSearchRequest request) {
        log.info("Richiesta di ricerca su indice {}: {}", request.getIndexName(), request.getQuery());
        ElasticsearchSearchResponse response = elasticsearchRepositoryService.search(request);
        return ResponseEntity.ok(ApiResponse.success(response, "Ricerca completata con successo"));
    }

    @GetMapping("/indices/{indexName}/documents")
    @Operation(summary = "Ottieni tutti i documenti di un indice", description = "Restituisce tutti i documenti di un indice con paginazione")
    public ResponseEntity<ApiResponse<ElasticsearchSearchResponse>> getAllDocuments(
            @Parameter(description = "Nome dell'indice") @PathVariable String indexName,
            @Parameter(description = "Offset per la paginazione") @RequestParam(defaultValue = "0") int from,
            @Parameter(description = "Numero di documenti da restituire") @RequestParam(defaultValue = "10") int size) {
        log.info("Richiesta di ottenere documenti dall'indice {} (from: {}, size: {})", indexName, from, size);
        ElasticsearchSearchResponse response = elasticsearchRepositoryService.getAllDocuments(indexName, from, size);
        return ResponseEntity.ok(ApiResponse.success(response, "Documenti recuperati con successo"));
    }

    @GetMapping("/indices/{indexName}/documents/{id}")
    @Operation(summary = "Ottieni un documento specifico", description = "Restituisce un documento specifico per ID da un indice")
    public ResponseEntity<ApiResponse<Map<String, Object>>> getDocumentById(
            @Parameter(description = "Nome dell'indice") @PathVariable String indexName,
            @Parameter(description = "ID del documento") @PathVariable String id) {
        log.info("Richiesta di ottenere documento {} dall'indice {}", id, indexName);
        Map<String, Object> document = elasticsearchRepositoryService.getDocumentById(indexName, id);
        return ResponseEntity.ok(ApiResponse.success(document, "Documento recuperato con successo"));
    }
}
