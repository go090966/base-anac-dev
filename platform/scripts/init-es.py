#!/usr/bin/env python3
"""Initialize Elasticsearch indices for the platform."""
import json
import sys
import time
import httpx

ES_URL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:9200"

INDICES = {
    "url-collections": {
        "settings": {"number_of_shards": 1, "number_of_replicas": 0},
        "mappings": {
            "properties": {
                "id":           {"type": "keyword"},
                "pa_id":        {"type": "keyword"},
                "pa_name":      {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "name":         {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "root_url":     {"type": "keyword"},
                "source":       {"type": "keyword"},
                "status":       {"type": "keyword"},
                "created_at":   {"type": "date"},
                "updated_at":   {"type": "date"},
                "created_by":   {"type": "keyword"},
                "stats": {
                    "type": "object",
                    "properties": {
                        "total_urls":       {"type": "integer"},
                        "total_size_bytes": {"type": "long"},
                        "by_mimetype":      {"type": "flattened"},
                        "by_section_l1":    {"type": "flattened"},
                        "by_enrichment":    {"type": "flattened"}
                    }
                },
                "config": {
                    "type": "object",
                    "properties": {
                        "file_types":      {"type": "keyword"},
                        "scan_mode":       {"type": "keyword"},
                        "metadata_level":  {"type": "keyword"},
                        "date_from":       {"type": "date"},
                        "date_to":         {"type": "date"},
                        "url_limit":       {"type": "integer"}
                    }
                }
            }
        }
    },
    "url-entries": {
        "settings": {"number_of_shards": 2, "number_of_replicas": 0},
        "mappings": {
            "properties": {
                "id":              {"type": "keyword"},
                "collection_id":   {"type": "keyword"},
                "original_url":    {"type": "keyword"},
                "archive_url":     {"type": "keyword"},
                "kind":            {"type": "keyword"},
                "parent_url":      {"type": "keyword"},
                "depth":           {"type": "integer"},
                "filename":        {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                "extension":       {"type": "keyword"},
                "cdx_metadata": {
                    "type": "object",
                    "properties": {
                        "timestamp":    {"type": "keyword"},
                        "mimetype":     {"type": "keyword"},
                        "statuscode":   {"type": "keyword"},
                        "digest":       {"type": "keyword"},
                        "length":       {"type": "long"}
                    }
                },
                "http_metadata": {
                    "type": "object",
                    "properties": {
                        "content_type":      {"type": "keyword"},
                        "content_length":    {"type": "long"},
                        "last_modified":     {"type": "date", "ignore_malformed": True},
                        "server":            {"type": "keyword"},
                        "resolved_filename": {"type": "keyword"}
                    }
                },
                "file_metadata": {
                    "type": "object",
                    "properties": {
                        "title":          {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                        "author":         {"type": "text", "fields": {"keyword": {"type": "keyword"}}},
                        "pages":          {"type": "integer"},
                        "words":          {"type": "integer"},
                        "creation_date":  {"type": "date", "ignore_malformed": True},
                        "producer":       {"type": "keyword"},
                        "keywords":       {"type": "keyword"},
                        "sheets":         {"type": "keyword"},
                        "tables_count":   {"type": "integer"},
                        "extra":          {"type": "flattened"}
                    }
                },
                "structure_metadata": {
                    "type": "object",
                    "properties": {
                        "at_section_l1":  {"type": "keyword"},
                        "at_section_l2":  {"type": "keyword"},
                        "confidence":     {"type": "float"},
                        "match_method":   {"type": "keyword"},
                        "path_text":      {"type": "text", "fields": {"keyword": {"type": "keyword"}}}
                    }
                },
                "user_metadata": {
                    "type": "object",
                    "properties": {
                        "tags":           {"type": "keyword"},
                        "notes":          {"type": "text"},
                        "review_status":  {"type": "keyword"},
                        "validity":       {"type": "keyword"},
                        "custom_fields":  {"type": "flattened"},
                        "updated_by":     {"type": "keyword"},
                        "updated_at":     {"type": "date"}
                    }
                },
                "enrichment_status": {
                    "type": "object",
                    "properties": {
                        "cdx":       {"type": "keyword"},
                        "http":      {"type": "keyword"},
                        "file":      {"type": "keyword"},
                        "structure": {"type": "keyword"}
                    }
                },
                "discovered_at":  {"type": "date"},
                "job_id":         {"type": "keyword"}
            }
        }
    },
    "admin-config": {
        "settings": {"number_of_shards": 1, "number_of_replicas": 0},
        "mappings": {
            "properties": {
                "config_type":   {"type": "keyword"},
                "config_key":    {"type": "keyword"},
                "config_value":  {"type": "object", "enabled": True},
                "updated_at":    {"type": "date"},
                "updated_by":    {"type": "keyword"}
            }
        }
    }
}


def wait_for_es(url: str, retries: int = 30, delay: float = 2.0):
    for i in range(retries):
        try:
            r = httpx.get(f"{url}/_cluster/health", timeout=5)
            if r.status_code == 200:
                print(f"✓ Elasticsearch ready at {url}")
                return True
        except Exception:
            pass
        print(f"  Waiting for ES... ({i+1}/{retries})")
        time.sleep(delay)
    print("✗ Elasticsearch not available")
    return False


def create_indices(url: str):
    if not wait_for_es(url):
        sys.exit(1)

    for name, body in INDICES.items():
        r = httpx.head(f"{url}/{name}", timeout=10)
        if r.status_code == 200:
            print(f"  Index '{name}' already exists — skipping")
            continue
        r = httpx.put(f"{url}/{name}", json=body, timeout=30)
        if r.status_code in (200, 201):
            print(f"✓ Created index '{name}'")
        else:
            print(f"✗ Failed to create '{name}': {r.status_code} {r.text}")


if __name__ == "__main__":
    create_indices(ES_URL)
