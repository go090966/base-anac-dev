package it.anticorruzione.dev.documentmanager.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * DTO per le richieste di ricerca su Elasticsearch
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ElasticsearchSearchRequest {

    private String indexName;
    private String query;
    private String field;
    private Integer from;
    private Integer size;
    private String sortField;
    private String sortOrder; // ASC or DESC
}
