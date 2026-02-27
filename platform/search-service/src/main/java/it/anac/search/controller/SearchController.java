package it.anac.search.controller;

import it.anac.search.model.SearchRequest;
import it.anac.search.model.SearchResponse;
import it.anac.search.service.SearchService;
import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.io.IOException;
import java.util.List;
import java.util.Map;

@RestController
@RequiredArgsConstructor
@CrossOrigin(origins = "*")
public class SearchController {

    private final SearchService searchService;

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "ok", "service", "search-service");
    }

    /**
     * Ricerca cross-collection URL entries.
     */
    @PostMapping("/entries")
    public ResponseEntity<SearchResponse> searchEntries(@RequestBody SearchRequest request) throws IOException {
        if (request.getPage() <= 0) request.setPage(1);
        if (request.getSize() <= 0) request.setSize(20);
        SearchResponse response = searchService.search(request);
        return ResponseEntity.ok(response);
    }

    /**
     * Ricerca GET semplificata.
     */
    @GetMapping("/entries")
    public ResponseEntity<SearchResponse> searchEntriesGet(
            @RequestParam(required = false) String q,
            @RequestParam(required = false) List<String> collectionIds,
            @RequestParam(required = false) String extension,
            @RequestParam(required = false) String atSectionL1,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size
    ) throws IOException {
        SearchRequest request = SearchRequest.builder()
                .query(q)
                .collectionIds(collectionIds)
                .page(page)
                .size(size)
                .build();

        if (extension != null || atSectionL1 != null) {
            var filters = new java.util.HashMap<String, String>();
            if (extension != null) filters.put("extension", extension);
            if (atSectionL1 != null) filters.put("structure_metadata.at_section_l1", atSectionL1);
            request.setFilters(filters);
        }

        return ResponseEntity.ok(searchService.search(request));
    }

    /**
     * Suggerimenti auto-complete.
     */
    @GetMapping("/suggest")
    public ResponseEntity<List<String>> suggest(
            @RequestParam String prefix,
            @RequestParam(defaultValue = "10") int limit
    ) throws IOException {
        return ResponseEntity.ok(searchService.suggest(prefix, limit));
    }

    /**
     * Ricerca collezioni.
     */
    @GetMapping("/collections")
    public ResponseEntity<SearchResponse> searchCollections(
            @RequestParam(required = false) String q,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size
    ) throws IOException {
        return ResponseEntity.ok(searchService.searchCollections(q, page, size));
    }
}
