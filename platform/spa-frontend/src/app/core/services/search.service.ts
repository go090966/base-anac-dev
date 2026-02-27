import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class SearchService {
  private baseUrl = '/api/search';

  constructor(private http: HttpClient) {}

  searchEntries(params: {
    q?: string;
    collectionIds?: string[];
    extension?: string;
    atSectionL1?: string;
    page?: number;
    size?: number;
  }): Observable<any> {
    let httpParams = new HttpParams();
    if (params.q) httpParams = httpParams.set('q', params.q);
    if (params.extension) httpParams = httpParams.set('extension', params.extension);
    if (params.atSectionL1) httpParams = httpParams.set('atSectionL1', params.atSectionL1);
    if (params.page) httpParams = httpParams.set('page', params.page.toString());
    if (params.size) httpParams = httpParams.set('size', params.size.toString());
    if (params.collectionIds) {
      params.collectionIds.forEach(id => {
        httpParams = httpParams.append('collectionIds', id);
      });
    }
    return this.http.get(`${this.baseUrl}/entries`, { params: httpParams });
  }

  suggest(prefix: string): Observable<string[]> {
    return this.http.get<string[]>(`${this.baseUrl}/suggest`, {
      params: new HttpParams().set('prefix', prefix),
    });
  }

  searchCollections(q: string, page: number = 1, size: number = 20): Observable<any> {
    return this.http.get(`${this.baseUrl}/collections`, {
      params: new HttpParams().set('q', q).set('page', page.toString()).set('size', size.toString()),
    });
  }
}
