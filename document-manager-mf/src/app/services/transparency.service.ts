import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable } from 'rxjs';
import { timeout, map } from 'rxjs/operators';
import { environment } from '../../environments/environment';

/* ── Interfaces ────────────────────────────────────────── */

/** Formato restituito da pt-scraper-bfs /api/administrations */
export interface Administration {
    code: string;
    name: string;
    type?: string;
    region?: string;
    city?: string;
    cap?: string;
    province?: string;
    address?: string;
    email?: string;
    pec?: string;
    website?: string;
    transparency_url?: string;
    cf?: string;
    last_update?: string;
    [key: string]: any;
}

export interface TreeNode {
    key?: string;
    label: string;
    title?: string;
    url?: string;
    children?: TreeNode[];
    files?: TreeFile[];
    type?: string;
    meta?: any;
}

export interface TreeFile {
    url: string;
    name: string;
    title?: string;
    size?: number;
    type?: string;
    node_kind?: string;
    meta?: any;
    path_text?: string;
    path_labeled?: string;
    lastModified?: string;
}

export interface RagSession {
    session_id: string;
    sources?: any[];
}

export interface FeatureFlags {
    [key: string]: boolean;
}

export interface PublishingSchema {
    key: string;
    label: string;
    fields?: any[];
}

export interface CrawlStatus {
    status: string;
    progress?: number;
    message?: string;
}

export interface SyncStatus {
    status: string;
    total?: number;
    processed?: number;
}

export interface AnalysisResult {
    summary?: string;
    details?: any;
    [key: string]: any;
}

/* ── Service ───────────────────────────────────────────── */

@Injectable({ providedIn: 'root' })
export class TransparencyService {

    private baseUrl = (environment as any).ptApiUrl ||
        (environment.production ? '/api/v1/transparency' : 'http://localhost:18081/api');

    constructor(private http: HttpClient) { }

    /* ── Feature flags ───────────────────────────────── */

    getFeatures(): Observable<FeatureFlags> {
        return this.http.get<FeatureFlags>(`${this.baseUrl}/features`);
    }

    /* ── Amministrazioni / IPA ───────────────────────── */

    searchAdministrations(query: string, limit = 50): Observable<Administration[]> {
        return this.http.get<any>(
            `${this.baseUrl}/administrations?q=${encodeURIComponent(query)}&limit=${limit}`
        ).pipe(
            timeout(15000),
            map(res => Array.isArray(res) ? res : (res?.data || []))
        );
    }

    getAdministration(code: string): Observable<Administration> {
        return this.http.get<any>(
            `${this.baseUrl}/administrations/${encodeURIComponent(code)}`
        ).pipe(
            timeout(15000),
            map(res => res?.data || res)
        );
    }

    getPAList(): Observable<Administration[]> {
        return this.http.get<any[]>(`${this.baseUrl}/pas`).pipe(
            map(items => (items || []).map(item => ({
                code: item.code || item.id || '',
                name: item.name || '',
                type: item.type || '',
                region: item.region || '',
                city: item.city || '',
                province: item.province || '',
                transparency_url: item.transparency_url || '',
                cf: item.cf || ''
            } as Administration)))
        );
    }

    /* ── Transparency URL discovery ──────────────────── */

    getTransparencyUrl(code: string): Observable<any> {
        return this.http.get<any>(
            `${this.baseUrl}/pa/${encodeURIComponent(code)}/transparency-url`
        ).pipe(timeout(30000));
    }

    /* ── Crawl & structure ───────────────────────────── */

    triggerCrawl(paId: string, body?: any): Observable<any> {
        return this.http.post<any>(
            `${this.baseUrl}/pa/${encodeURIComponent(paId)}/crawl`,
            body || {}
        ).pipe(timeout(120000));
    }

    getStructure(paId: string, rootUrl?: string, fresh?: boolean, schema?: string): Observable<TreeNode[]> {
        let url = `${this.baseUrl}/pa/${encodeURIComponent(paId)}/structure`;
        const params: string[] = [];
        if (rootUrl) { params.push(`url=${encodeURIComponent(rootUrl)}`); }
        if (fresh) { params.push('fresh=1'); }
        if (schema) { params.push(`schema=${encodeURIComponent(schema)}`); }
        if (params.length) { url += '?' + params.join('&'); }
        return this.http.get<any>(url).pipe(
            timeout(30000),
            map(res => {
                // API returns { title, type, children } root object
                const root = res || {};
                const children = Array.isArray(res) ? res : (root.children || []);
                return children.map((n: any) => this.mapTreeNode(n));
            })
        );
    }

    getFiles(paId: string, rootUrl?: string, query?: string, limit?: number): Observable<TreeFile[]> {
        let url = `${this.baseUrl}/pa/${encodeURIComponent(paId)}/files`;
        const params: string[] = [];
        if (rootUrl) { params.push(`url=${encodeURIComponent(rootUrl)}`); }
        if (query) { params.push(`q=${encodeURIComponent(query)}`); }
        if (limit) { params.push(`limit=${limit}`); }
        if (params.length) { url += '?' + params.join('&'); }
        return this.http.get<any[]>(url).pipe(
            timeout(30000),
            map((res: any) => {
                const files = Array.isArray(res) ? res : (res?.files || res?.data || []);
                return (files || []).map((f: any) => ({
                    ...f,
                    name: f.name || f.title || f.url || '',
                }));
            })
        );
    }

    /* ── Export ───────────────────────────────────────── */

    getExportUrl(paId: string, format: string): string {
        return `${this.baseUrl}/pa/${encodeURIComponent(paId)}/export?format=${format}`;
    }

    /** Recursively map API tree nodes (title → label) */
    private mapTreeNode(node: any): TreeNode {
        return {
            key: node.url || node.title || '',
            label: node.title || node.label || '',
            title: node.title,
            url: node.url,
            type: node.type,
            meta: node.meta,
            children: (node.children || []).map((c: any) => this.mapTreeNode(c)),
            files: node.files,
        };
    }

    /* ── Analysis ────────────────────────────────────── */

    getStrategicAnalysis(paId: string): Observable<AnalysisResult> {
        return this.http.get<AnalysisResult>(
            `${this.baseUrl}/pa/${encodeURIComponent(paId)}/analysis/strategic`
        ).pipe(timeout(60000));
    }

    auditBilanci(paId: string): Observable<any> {
        return this.http.get<any>(
            `${this.baseUrl}/pa/${encodeURIComponent(paId)}/audit/bilanci`
        ).pipe(timeout(60000));
    }

    analyzeDocument(body: any): Observable<any> {
        return this.http.post<any>(`${this.baseUrl}/analyze`, body)
            .pipe(timeout(180000));
    }

    getBilanciDataset(body?: any): Observable<any> {
        return this.http.post<any>(
            `${this.baseUrl}/bilanci/analysis/dataset`,
            body || {}
        ).pipe(timeout(180000));
    }

    /* ── RAG ─────────────────────────────────────────── */

    ragAnalyzePdf(body: any): Observable<any> {
        return this.http.post<any>(
            `${this.baseUrl}/pipeline/rag/pdf`, body
        ).pipe(timeout(120000));
    }

    validateRagDocuments(body: any): Observable<any> {
        return this.http.post<any>(
            `${this.baseUrl}/rag/validate-documents`, body
        ).pipe(timeout(300000));  // 5 min – validation may download & check documents
    }

    createRagSession(body: any): Observable<RagSession> {
        return this.http.post<RagSession>(
            `${this.baseUrl}/rag/sessions`, body
        ).pipe(timeout(300000));  // 5 min – session creation downloads & indexes PDFs
    }

    getRagSources(sessionId: string): Observable<any> {
        return this.http.get<any>(
            `${this.baseUrl}/rag/sessions/${sessionId}/sources`
        ).pipe(timeout(15000));
    }

    /**
     * Returns the URL for an SSE stream – caller will use EventSource directly.
     */
    getRagChatStreamUrl(sessionId: string): string {
        return `${this.baseUrl}/rag/chat/${sessionId}/stream`;
    }

    /* ── Publishing / Schemas ────────────────────────── */

    getPublishingSchemas(): Observable<PublishingSchema[]> {
        return this.http.get<PublishingSchema[]>(
            `${this.baseUrl}/publishing/schemas`
        );
    }

    evaluateBatch(body: any): Observable<any> {
        return this.http.post<any>(
            `${this.baseUrl}/publishing/evaluate-batch`, body
        ).pipe(timeout(60000));
    }

    extractStructuredData(body: any): Observable<any> {
        return this.http.post<any>(
            `${this.baseUrl}/publishing/extract`, body
        ).pipe(timeout(180000));
    }

    uploadPublishing(body: any): Observable<any> {
        return this.http.post<any>(
            `${this.baseUrl}/publishing/upload`, body
        ).pipe(timeout(60000));
    }

    /* ── IPA Sync ────────────────────────────────────── */

    triggerSync(): Observable<any> {
        return this.http.post<any>(`${this.baseUrl}/sync`, {});
    }

    getSyncStatus(): Observable<SyncStatus> {
        return this.http.get<SyncStatus>(`${this.baseUrl}/sync/status`);
    }

    /* ── Download proxy ──────────────────────────────── */

    getDownloadUrl(url: string): string {
        return `${this.baseUrl}/download?url=${encodeURIComponent(url)}`;
    }
}
