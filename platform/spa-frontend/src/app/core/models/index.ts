/** Modelli core della piattaforma. */

export interface Collection {
  id: string;
  name: string;
  description: string;
  root_url: string;
  source: 'cdx' | 'live';
  pa_code?: string;
  config: CollectionConfig;
  status: string;
  stats: CollectionStats;
  tags: string[];
  created_at: string;
  updated_at: string;
}

export interface CollectionConfig {
  file_types: string[];
  scan_mode: string;
  url_limit: number;
  date_from?: string;
  date_to?: string;
}

export interface CollectionStats {
  total_urls: number;
  total_files: number;
  total_size_bytes: number;
  by_extension?: Record<string, number>;
  by_section?: Record<string, number>;
}

export interface UrlEntry {
  id: string;
  collection_id: string;
  original_url: string;
  archive_url?: string;
  kind: 'file' | 'folder';
  parent_url?: string;
  depth: number;
  filename: string;
  extension: string;
  cdx_metadata?: CdxMetadata;
  http_metadata?: HttpMetadata;
  file_metadata?: FileMetadata;
  structure_metadata?: StructureMetadata;
  user_metadata?: UserMetadata;
  enrichment_status: EnrichmentStatus;
  discovered_at: string;
}

export interface CdxMetadata {
  timestamp: string;
  mimetype: string;
  statuscode: number;
  digest: string;
  length: number;
}

export interface HttpMetadata {
  status_code: number;
  content_type: string;
  content_length: number;
  last_modified?: string;
  server?: string;
  filename_from_header?: string;
}

export interface FileMetadata {
  format: string;
  pages?: number;
  word_count?: number;
  title?: string;
  author?: string;
  keywords?: string[];
  [key: string]: any;
}

export interface StructureMetadata {
  at_section_l1?: string;
  at_section_l2?: string;
  confidence: number;
  match_method: string;
  path_text: string;
}

export interface UserMetadata {
  tags: string[];
  notes?: string;
  starred: boolean;
}

export interface EnrichmentStatus {
  cdx: string;
  http: string;
  file: string;
  structure: string;
}

export interface TreeNode {
  label: string;
  code?: string;
  kind: 'folder' | 'file' | 'section';
  url?: string;
  children: TreeNode[];
  metadata: Record<string, any>;
}

export interface PaginatedResponse<T> {
  total: number;
  page: number;
  size: number;
  items: T[];
}

export interface Job {
  id: string;
  type: string;
  status: string;
  collection_id: string;
  progress: number;
  message: string;
  created_at: string;
  updated_at: string;
  completed_at?: string;
  error_details?: any;
}

export interface ServiceHealth {
  name: string;
  url: string;
  status: 'ok' | 'degraded' | 'down' | 'unknown';
  response_time_ms: number;
  error?: string;
}
