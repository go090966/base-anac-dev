package it.anac.search.model;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class SearchResponse {
    private List<Map<String, Object>> hits;
    private long total;
    private int page;
    private int size;
    private Map<String, List<AggregationBucket>> aggregations;
    private long tookMs;

    @Data
    @Builder
    @NoArgsConstructor
    @AllArgsConstructor
    public static class AggregationBucket {
        private String key;
        private long count;
    }
}
