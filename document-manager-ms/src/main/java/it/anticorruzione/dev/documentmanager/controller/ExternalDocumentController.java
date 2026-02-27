package it.anticorruzione.dev.documentmanager.controller;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import it.anticorruzione.dev.documentmanager.dto.ApiResponse;
import it.anticorruzione.dev.documentmanager.dto.MetadataUpdateRequest;
import it.anticorruzione.dev.documentmanager.elasticsearch.ExternalDocument;
import it.anticorruzione.dev.documentmanager.service.ExternalDocumentService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/v1/external-documents")
@RequiredArgsConstructor
@Tag(name = "Documenti Esterni", description = "API per la gestione di documenti da indice Elasticsearch esterno")
public class ExternalDocumentController {

    private final ExternalDocumentService externalDocumentService;

    @GetMapping
    @Operation(summary = "Recupera tutti i documenti dall'indice (o dall'indice default)")
    public ResponseEntity<ApiResponse<List<ExternalDocument>>> getAllDocuments(
            @RequestParam(required = false) String index) {
        List<ExternalDocument> documents = externalDocumentService.findAll(index);
        return ResponseEntity.ok(ApiResponse.success(documents, 
                "Trovati " + documents.size() + " documenti"));
    }

    @GetMapping("/{id}")
    @Operation(summary = "Recupera un documento esterno per ID")
    public ResponseEntity<ApiResponse<ExternalDocument>> getDocumentById(
            @PathVariable String id,
            @RequestParam(required = false) String index) {
        ExternalDocument document = externalDocumentService.findById(index, id);
        return ResponseEntity.ok(ApiResponse.success(document, "Documento recuperato con successo"));
    }

    @GetMapping("/search")
    @Operation(summary = "Ricerca full-text su tutti i campi")
    public ResponseEntity<ApiResponse<List<ExternalDocument>>> searchDocuments(
            @RequestParam String query,
            @RequestParam(required = false) String index) {
        List<ExternalDocument> documents = externalDocumentService.searchFullText(index, query);
        return ResponseEntity.ok(ApiResponse.success(documents, 
                "Trovati " + documents.size() + " risultati"));
    }

    @GetMapping("/titolo")
    @Operation(summary = "Cerca documenti per titolo")
    public ResponseEntity<ApiResponse<List<ExternalDocument>>> searchByTitolo(
            @RequestParam String titolo,
            @RequestParam(required = false) String index) {
        List<ExternalDocument> documents = externalDocumentService.findByTitolo(index, titolo);
        return ResponseEntity.ok(ApiResponse.success(documents, 
                "Trovati " + documents.size() + " risultati"));
    }

    @GetMapping("/autore/{autore}")
    @Operation(summary = "Cerca documenti per autore")
    public ResponseEntity<ApiResponse<List<ExternalDocument>>> searchByAutore(
            @PathVariable String autore,
            @RequestParam(required = false) String index) {
        List<ExternalDocument> documents = externalDocumentService.findByAutore(index, autore);
        return ResponseEntity.ok(ApiResponse.success(documents, 
                "Trovati " + documents.size() + " risultati"));
    }

    @GetMapping("/categoria/{categoria}")
    @Operation(summary = "Cerca documenti per categoria")
    public ResponseEntity<ApiResponse<List<ExternalDocument>>> searchByCategoria(
            @PathVariable String categoria,
            @RequestParam(required = false) String index) {
        List<ExternalDocument> documents = externalDocumentService.findByCategoria(index, categoria);
        return ResponseEntity.ok(ApiResponse.success(documents, 
                "Trovati " + documents.size() + " risultati"));
    }

    @GetMapping("/stato/{stato}")
    @Operation(summary = "Cerca documenti per stato")
    public ResponseEntity<ApiResponse<List<ExternalDocument>>> searchByStato(
            @PathVariable String stato,
            @RequestParam(required = false) String index) {
        List<ExternalDocument> documents = externalDocumentService.findByStato(index, stato);
        return ResponseEntity.ok(ApiResponse.success(documents, 
                "Trovati " + documents.size() + " risultati"));
    }

    @GetMapping("/tag/{tag}")
    @Operation(summary = "Cerca documenti per tag")
    public ResponseEntity<ApiResponse<List<ExternalDocument>>> searchByTag(
            @PathVariable String tag,
            @RequestParam(required = false) String index) {
        List<ExternalDocument> documents = externalDocumentService.findByTag(index, tag);
        return ResponseEntity.ok(ApiResponse.success(documents, 
                "Trovati " + documents.size() + " risultati"));
    }

    @PutMapping("/{id}/metadata")
    @Operation(summary = "Aggiorna i metadati di un documento")
    public ResponseEntity<ApiResponse<ExternalDocument>> updateMetadata(
            @PathVariable String id,
            @RequestBody MetadataUpdateRequest request,
            @RequestParam(required = false) String index) {
        ExternalDocument document = externalDocumentService.updateMetadata(index, id, request.getMetadata());
        return ResponseEntity.ok(ApiResponse.success(document, "Metadati aggiornati con successo"));
    }

    @GetMapping("/config/editable-fields")
    @Operation(summary = "Recupera la lista dei campi modificabili (per l'indice specificato o default)")
    public ResponseEntity<ApiResponse<List<String>>> getEditableFields(
            @RequestParam(required = false) String index) {
        List<String> fields = externalDocumentService.getEditableFields(index);
        return ResponseEntity.ok(ApiResponse.success(fields, "Campi modificabili"));
    }

    @GetMapping("/config/display-fields")
    @Operation(summary = "Recupera la lista dei campi da visualizzare (per l'indice specificato o default)")
    public ResponseEntity<ApiResponse<List<String>>> getDisplayFields(
            @RequestParam(required = false) String index) {
        List<String> fields = externalDocumentService.getDisplayFields(index);
        return ResponseEntity.ok(ApiResponse.success(fields, "Campi visualizzabili"));
    }
}
