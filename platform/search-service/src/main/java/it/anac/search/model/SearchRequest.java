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
public class SearchRequest {
    private String query;
    private List<String> collectionIds;
    private Map<String, String> filters;
    private String sortBy;
    private String sortOrder;
    private int page;
    private int size;
    private List<String> aggregations;
}
