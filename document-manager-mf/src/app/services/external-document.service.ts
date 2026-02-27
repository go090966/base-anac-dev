import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { map, timeout } from 'rxjs/operators';
import { environment } from '../../environments/environment';

/**
 * Modello completamente dinamico: tutti i campi ES sono in `fields`.
 * Funziona con qualsiasi schema di indice (transparency-tree, rag-chunks, ecc.)
 */
export interface ExternalDocument {
    id?: string;
    fields?: { [key: string]: any };
}

export interface MetadataUpdateRequest {
    metadata: { [key: string]: any };
}

@Injectable({
    providedIn: 'root'
})
export class ExternalDocumentService {
    private apiUrl = `${environment.apiUrl}/external-documents`;
    private elasticsearchUrl = `${environment.apiUrl}/elasticsearch`;

    constructor(private http: HttpClient) { }

    private indexParam(index?: string): string {
        return index ? `&index=${encodeURIComponent(index)}` : '';
    }

    getAvailableIndices(): Observable<string[]> {
        return this.http.get<ApiResponse<string[]>>(`${this.elasticsearchUrl}/indices`)
            .pipe(timeout(15000), map(response => response.data));
    }

    getIndexMetadata(index: string): Observable<any> {
        return this.http.get<ApiResponse<any>>(`${this.elasticsearchUrl}/indices/${index}/metadata`)
            .pipe(timeout(15000), map(response => response.data));
    }

    getIndexType(index: string): Observable<any> {
        return this.http.get<ApiResponse<any>>(`${this.elasticsearchUrl}/indices/${index}/type`)
            .pipe(map(response => response.data));
    }

    getIndexStats(index: string): Observable<any> {
        return this.http.get<ApiResponse<any>>(`${this.elasticsearchUrl}/indices/${index}/stats`)
            .pipe(map(response => response.data));
    }

    getAll(index?: string): Observable<ExternalDocument[]> {
        const q = index ? `?index=${encodeURIComponent(index)}` : '';
        return this.http.get<ApiResponse<ExternalDocument[]>>(`${this.apiUrl}${q}`)
            .pipe(timeout(30000), map(response => response.data));
    }

    getById(id: string, index?: string): Observable<ExternalDocument> {
        const q = index ? `?index=${encodeURIComponent(index)}` : '';
        return this.http.get<ApiResponse<ExternalDocument>>(`${this.apiUrl}/${id}${q}`)
            .pipe(map(response => response.data));
    }

    search(query: string, index?: string): Observable<ExternalDocument[]> {
        const base = `${this.apiUrl}/search?query=${encodeURIComponent(query)}`;
        return this.http.get<ApiResponse<ExternalDocument[]>>(base + this.indexParam(index))
            .pipe(timeout(30000), map(response => response.data));
    }

    searchByTitolo(titolo: string, index?: string): Observable<ExternalDocument[]> {
        const base = `${this.apiUrl}/titolo?titolo=${encodeURIComponent(titolo)}`;
        return this.http.get<ApiResponse<ExternalDocument[]>>(base + this.indexParam(index))
            .pipe(map(response => response.data));
    }

    searchByAutore(autore: string, index?: string): Observable<ExternalDocument[]> {
        const base = `${this.apiUrl}/autore/${encodeURIComponent(autore)}`;
        return this.http.get<ApiResponse<ExternalDocument[]>>(base + (index ? `?index=${encodeURIComponent(index)}` : ''))
            .pipe(map(response => response.data));
    }

    searchByCategoria(categoria: string, index?: string): Observable<ExternalDocument[]> {
        const base = `${this.apiUrl}/categoria/${encodeURIComponent(categoria)}`;
        return this.http.get<ApiResponse<ExternalDocument[]>>(base + (index ? `?index=${encodeURIComponent(index)}` : ''))
            .pipe(map(response => response.data));
    }

    searchByStato(stato: string, index?: string): Observable<ExternalDocument[]> {
        const base = `${this.apiUrl}/stato/${encodeURIComponent(stato)}`;
        return this.http.get<ApiResponse<ExternalDocument[]>>(base + (index ? `?index=${encodeURIComponent(index)}` : ''))
            .pipe(map(response => response.data));
    }

    searchByTag(tag: string, index?: string): Observable<ExternalDocument[]> {
        const base = `${this.apiUrl}/tag/${encodeURIComponent(tag)}`;
        return this.http.get<ApiResponse<ExternalDocument[]>>(base + (index ? `?index=${encodeURIComponent(index)}` : ''))
            .pipe(map(response => response.data));
    }

    updateMetadata(id: string, metadata: { [key: string]: any }, index?: string): Observable<ExternalDocument> {
        const request: MetadataUpdateRequest = { metadata };
        const url = index ? `${this.apiUrl}/${id}/metadata?index=${encodeURIComponent(index)}` : `${this.apiUrl}/${id}/metadata`;
        return this.http.put<ApiResponse<ExternalDocument>>(url, request)
            .pipe(map(response => response.data));
    }

    getEditableFields(index?: string): Observable<string[]> {
        const q = index ? `?index=${encodeURIComponent(index)}` : '';
        return this.http.get<ApiResponse<string[]>>(`${this.apiUrl}/config/editable-fields${q}`)
            .pipe(map(response => response.data));
    }

    getDisplayFields(index?: string): Observable<string[]> {
        const q = index ? `?index=${encodeURIComponent(index)}` : '';
        return this.http.get<ApiResponse<string[]>>(`${this.apiUrl}/config/display-fields${q}`)
            .pipe(map(response => response.data));
    }
}

interface ApiResponse<T> {
    success: boolean;
    message?: string;
    data: T;
    timestamp?: string;
}
