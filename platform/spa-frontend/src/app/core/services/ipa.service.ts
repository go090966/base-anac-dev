import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class IpaService {
  private baseUrl = '/api/ipa';

  constructor(private http: HttpClient) {}

  search(query: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/search`, {
      params: new HttpParams().set('q', query),
    });
  }

  getDetail(paId: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/${paId}`);
  }

  getTransparencyUrl(paId: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/${paId}/transparency-url`);
  }
}
