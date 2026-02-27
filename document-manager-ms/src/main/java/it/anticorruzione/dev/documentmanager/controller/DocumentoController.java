package it.anticorruzione.dev.documentmanager.controller;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import it.anticorruzione.dev.documentmanager.dto.ApiResponse;
import it.anticorruzione.dev.documentmanager.dto.DocumentoDTO;
import it.anticorruzione.dev.documentmanager.dto.DocumentoRequest;
import it.anticorruzione.dev.documentmanager.service.DocumentoService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import javax.validation.Valid;
import java.util.List;

@RestController
@RequestMapping("/api/v1/documenti")
@RequiredArgsConstructor
@Tag(name = "Documenti", description = "API per la gestione dei documenti")
public class DocumentoController {

    private final DocumentoService documentoService;

    @GetMapping
    @Operation(summary = "Recupera tutti i documenti")
    public ResponseEntity<ApiResponse<List<DocumentoDTO>>> getAllDocumenti() {
        List<DocumentoDTO> documenti = documentoService.findAll();
        return ResponseEntity.ok(ApiResponse.success(documenti, "Documenti recuperati con successo"));
    }

    @GetMapping("/{id}")
    @Operation(summary = "Recupera un documento per ID")
    public ResponseEntity<ApiResponse<DocumentoDTO>> getDocumentoById(@PathVariable Long id) {
        DocumentoDTO documento = documentoService.findById(id);
        return ResponseEntity.ok(ApiResponse.success(documento, "Documento recuperato con successo"));
    }

    @PostMapping
    @Operation(summary = "Crea un nuovo documento")
    public ResponseEntity<ApiResponse<DocumentoDTO>> createDocumento(@Valid @RequestBody DocumentoRequest request) {
        DocumentoDTO created = documentoService.create(request);
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.success(created, "Documento creato con successo"));
    }

    @PutMapping("/{id}")
    @Operation(summary = "Aggiorna un documento esistente")
    public ResponseEntity<ApiResponse<DocumentoDTO>> updateDocumento(
            @PathVariable Long id,
            @Valid @RequestBody DocumentoRequest request) {
        DocumentoDTO updated = documentoService.update(id, request);
        return ResponseEntity.ok(ApiResponse.success(updated, "Documento aggiornato con successo"));
    }

    @DeleteMapping("/{id}")
    @Operation(summary = "Elimina un documento")
    public ResponseEntity<ApiResponse<Void>> deleteDocumento(@PathVariable Long id) {
        documentoService.delete(id);
        return ResponseEntity.ok(ApiResponse.success(null, "Documento eliminato con successo"));
    }

    @GetMapping("/stato/{stato}")
    @Operation(summary = "Cerca documenti per stato")
    public ResponseEntity<ApiResponse<List<DocumentoDTO>>> getDocumentiByStato(@PathVariable String stato) {
        List<DocumentoDTO> documenti = documentoService.findByStato(stato);
        return ResponseEntity.ok(ApiResponse.success(documenti, "Documenti filtrati per stato"));
    }

    @GetMapping("/categoria/{categoria}")
    @Operation(summary = "Cerca documenti per categoria")
    public ResponseEntity<ApiResponse<List<DocumentoDTO>>> getDocumentiByCategoria(@PathVariable String categoria) {
        List<DocumentoDTO> documenti = documentoService.findByCategoria(categoria);
        return ResponseEntity.ok(ApiResponse.success(documenti, "Documenti filtrati per categoria"));
    }

    @GetMapping("/search")
    @Operation(summary = "Cerca documenti per titolo")
    public ResponseEntity<ApiResponse<List<DocumentoDTO>>> searchDocumenti(@RequestParam String titolo) {
        List<DocumentoDTO> documenti = documentoService.search(titolo);
        return ResponseEntity.ok(ApiResponse.success(documenti, "Risultati della ricerca"));
    }
}