package it.anticorruzione.dev.documentmanager.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

/**
 * DTO per le risposte di ricerca su Elasticsearch
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ElasticsearchSearchResponse {

    private String indexName;
    private Long totalHits;
    private Float maxScore;
    private List<Map<String, Object>> documents;
    private Long tookMillis;
}
