package it.anticorruzione.dev.documentmanager.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.Map;

/**
 * DTO per rappresentare un indice Elasticsearch
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ElasticsearchIndexDTO {

    private String name;
    private String uuid;
    private Long docsCount;
    private Long storeSizeBytes;
    private String health;
    private String status;
    private Map<String, Object> settings;
    private Map<String, Object> mappings;
}
