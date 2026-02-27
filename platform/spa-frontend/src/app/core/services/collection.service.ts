import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { Collection } from '@core/models';

@Injectable({ providedIn: 'root' })
export class CollectionService {
  private baseUrl = '/api/collections';

  constructor(private http: HttpClient) {}

  list(params?: { q?: string; source?: string; status?: string; page?: number; size?: number }): Observable<any> {
    let httpParams = new HttpParams();
    if (params?.q) httpParams = httpParams.set('q', params.q);
    if (params?.source) httpParams = httpParams.set('source', params.source);
    if (params?.status) httpParams = httpParams.set('status', params.status);
    if (params?.page) httpParams = httpParams.set('page', params.page.toString());
    if (params?.size) httpParams = httpParams.set('size', params.size.toString());
    return this.http.get(this.baseUrl, { params: httpParams });
  }

  get(id: string): Observable<Collection> {
    return this.http.get<Collection>(`${this.baseUrl}/${id}`);
  }

  create(data: Partial<Collection>): Observable<Collection> {
    return this.http.post<Collection>(this.baseUrl, data);
  }

  update(id: string, data: Partial<Collection>): Observable<Collection> {
    return this.http.put<Collection>(`${this.baseUrl}/${id}`, data);
  }

  delete(id: string): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/${id}`);
  }

  // Entries
  listEntries(collectionId: string, params?: any): Observable<any> {
    let httpParams = new HttpParams();
    if (params) {
      Object.entries(params).forEach(([k, v]) => {
        if (v !== null && v !== undefined) {
          httpParams = httpParams.set(k, String(v));
        }
      });
    }
    return this.http.get(`${this.baseUrl}/${collectionId}/entries`, { params: httpParams });
  }

  getEntry(collectionId: string, entryId: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/${collectionId}/entries/${entryId}`);
  }

  // Actions
  discover(collectionId: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/${collectionId}/discover`, {});
  }

  enrich(collectionId: string, level: string = 'http'): Observable<any> {
    return this.http.post(`${this.baseUrl}/${collectionId}/enrich`, {}, {
      params: new HttpParams().set('level', level),
    });
  }

  classify(collectionId: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/${collectionId}/classify`, {});
  }

  getTree(collectionId: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/${collectionId}/tree`);
  }

  getStats(collectionId: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/${collectionId}/stats`);
  }

  exportCollection(collectionId: string, format: string = 'json'): Observable<any> {
    return this.http.get(`${this.baseUrl}/${collectionId}/export`, {
      params: new HttpParams().set('format', format),
    });
  }

  // Jobs
  listJobs(collectionId?: string): Observable<any> {
    if (collectionId) {
      return this.http.get(`${this.baseUrl}/${collectionId}/jobs`);
    }
    return this.http.get(`${this.baseUrl}/jobs`);
  }

  getJob(jobId: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/jobs/${jobId}`);
  }

  // Bulk
  bulkTag(collectionId: string, entryIds: string[], tags: string[]): Observable<any> {
    return this.http.post(`${this.baseUrl}/${collectionId}/entries/bulk-tag`, { entry_ids: entryIds, tags });
  }

  bulkDelete(collectionId: string, entryIds: string[]): Observable<any> {
    return this.http.post(`${this.baseUrl}/${collectionId}/entries/bulk-delete`, { entry_ids: entryIds });
  }
}
