package it.anac.search.service;

import co.elastic.clients.elasticsearch.ElasticsearchClient;
import co.elastic.clients.elasticsearch._types.SortOrder;
import co.elastic.clients.elasticsearch._types.query_dsl.*;
import co.elastic.clients.elasticsearch.core.SearchResponse;
import co.elastic.clients.elasticsearch.core.search.Hit;
import it.anac.search.model.SearchRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
@Slf4j
public class SearchService {

    private final ElasticsearchClient esClient;

    private static final String URL_ENTRIES_INDEX = "url-entries";
    private static final String COLLECTIONS_INDEX = "url-collections";

    /**
     * Ricerca cross-collection con multi_match, filtri e aggregazioni.
     */
    public it.anac.search.model.SearchResponse search(SearchRequest request) throws IOException {
        long start = System.currentTimeMillis();

        // Build query
        BoolQuery.Builder boolBuilder = new BoolQuery.Builder();

        // Full-text search
        if (request.getQuery() != null && !request.getQuery().isBlank()) {
            boolBuilder.must(m -> m.multiMatch(mm -> mm
                    .query(request.getQuery())
                    .fields("filename^3", "original_url^2", "structure_metadata.at_section_l1",
                            "structure_metadata.at_section_l2", "file_metadata.title")
                    .type(TextQueryType.BestFields)
                    .fuzziness("AUTO")
            ));
        } else {
            boolBuilder.must(m -> m.matchAll(ma -> ma));
        }

        // Collection filter
        if (request.getCollectionIds() != null && !request.getCollectionIds().isEmpty()) {
            boolBuilder.filter(f -> f.terms(t -> t
                    .field("collection_id")
                    .terms(tv -> tv.value(request.getCollectionIds().stream()
                            .map(co.elastic.clients.elasticsearch._types.FieldValue::of)
                            .collect(Collectors.toList())))
            ));
        }

        // Dynamic filters
        if (request.getFilters() != null) {
            for (Map.Entry<String, String> filter : request.getFilters().entrySet()) {
                String field = filter.getKey();
                String value = filter.getValue();
                boolBuilder.filter(f -> f.term(t -> t.field(field).value(value)));
            }
        }

        int from = Math.max(0, (request.getPage() - 1) * request.getSize());

        // Esegui ricerca
        var searchBuilder = new co.elastic.clients.elasticsearch.core.SearchRequest.Builder()
                .index(URL_ENTRIES_INDEX)
                .query(q -> q.bool(boolBuilder.build()))
                .from(from)
                .size(request.getSize());

        // Sorting
        if (request.getSortBy() != null && !request.getSortBy().isBlank()) {
            SortOrder order = "asc".equalsIgnoreCase(request.getSortOrder())
                    ? SortOrder.Asc : SortOrder.Desc;
            searchBuilder.sort(s -> s.field(sf -> sf.field(request.getSortBy()).order(order)));
        }

        // Aggregations
        if (request.getAggregations() != null) {
            for (String aggField : request.getAggregations()) {
                String aggName = "agg_" + aggField.replace(".", "_");
                searchBuilder.aggregations(aggName, a -> a.terms(t -> t.field(aggField).size(50)));
            }
        }

        SearchResponse<Map> esResponse = esClient.search(searchBuilder.build(), Map.class);
        long tookMs = System.currentTimeMillis() - start;

        // Parse results
        List<Map<String, Object>> hits = new ArrayList<>();
        for (Hit<Map> hit : esResponse.hits().hits()) {
            Map<String, Object> doc = hit.source();
            if (doc != null) {
                doc.put("_id", hit.id());
                doc.put("_score", hit.score());
                hits.add(doc);
            }
        }

        // Parse aggregations
        Map<String, List<it.anac.search.model.SearchResponse.AggregationBucket>> aggs = new HashMap<>();
        if (request.getAggregations() != null) {
            for (String aggField : request.getAggregations()) {
                String aggName = "agg_" + aggField.replace(".", "_");
                var esAgg = esResponse.aggregations().get(aggName);
                if (esAgg != null && esAgg.isSterms()) {
                    List<it.anac.search.model.SearchResponse.AggregationBucket> buckets =
                            esAgg.sterms().buckets().array().stream()
                                    .map(b -> it.anac.search.model.SearchResponse.AggregationBucket.builder()
                                            .key(b.key().stringValue())
                                            .count(b.docCount())
                                            .build())
                                    .collect(Collectors.toList());
                    aggs.put(aggField, buckets);
                }
            }
        }

        return it.anac.search.model.SearchResponse.builder()
                .hits(hits)
                .total(esResponse.hits().total() != null ? esResponse.hits().total().value() : 0)
                .page(request.getPage())
                .size(request.getSize())
                .aggregations(aggs)
                .tookMs(tookMs)
                .build();
    }

    /**
     * Suggerimenti auto-complete basati su prefix.
     */
    public List<String> suggest(String prefix, int limit) throws IOException {
        var response = esClient.search(s -> s
                .index(URL_ENTRIES_INDEX)
                .query(q -> q.prefix(p -> p.field("filename").value(prefix.toLowerCase())))
                .size(limit)
                .source(src -> src.filter(f -> f.includes("filename"))),
                Map.class
        );

        return response.hits().hits().stream()
                .map(h -> (String) h.source().get("filename"))
                .filter(Objects::nonNull)
                .distinct()
                .collect(Collectors.toList());
    }

    /**
     * Ricerca collezioni.
     */
    public it.anac.search.model.SearchResponse searchCollections(String query, int page, int size) throws IOException {
        long start = System.currentTimeMillis();

        var response = esClient.search(s -> s
                .index(COLLECTIONS_INDEX)
                .query(q -> {
                    if (query != null && !query.isBlank()) {
                        return q.multiMatch(mm -> mm
                                .query(query)
                                .fields("name^3", "description", "root_url", "tags")
                                .fuzziness("AUTO"));
                    }
                    return q.matchAll(ma -> ma);
                })
                .from(Math.max(0, (page - 1) * size))
                .size(size),
                Map.class
        );

        List<Map<String, Object>> hits = response.hits().hits().stream()
                .map(h -> {
                    Map<String, Object> doc = h.source();
                    if (doc != null) doc.put("_id", h.id());
                    return doc;
                })
                .filter(Objects::nonNull)
                .collect(Collectors.toList());

        return it.anac.search.model.SearchResponse.builder()
                .hits(hits)
                .total(response.hits().total() != null ? response.hits().total().value() : 0)
                .page(page)
                .size(size)
                .tookMs(System.currentTimeMillis() - start)
                .build();
    }
}
