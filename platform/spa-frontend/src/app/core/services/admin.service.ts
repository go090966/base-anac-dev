import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class AdminService {
  private baseUrl = '/api/admin';

  constructor(private http: HttpClient) {}

  // Health
  getHealth(): Observable<any> {
    return this.http.get(`${this.baseUrl}/health/services`);
  }

  getServicesHealth(): Observable<any> {
    return this.http.get(`${this.baseUrl}/health/services`);
  }

  // Tabella 1
  getTabella1(): Observable<any> {
    return this.http.get(`${this.baseUrl}/tabella1`);
  }

  updateTabella1(sections: any[]): Observable<any> {
    return this.http.put(`${this.baseUrl}/tabella1`, { sections });
  }

  createTabella1Section(section: any): Observable<any> {
    return this.http.put(`${this.baseUrl}/tabella1`, { sections: [section] });
  }

  updateTabella1Section(id: string, section: any): Observable<any> {
    return this.http.put(`${this.baseUrl}/tabella1`, { sections: [section] });
  }

  deleteTabella1Section(id: string): Observable<any> {
    return this.http.put(`${this.baseUrl}/tabella1`, { remove: [id] });
  }

  // Config
  getConfig(): Observable<any> {
    return this.http.get(`${this.baseUrl}/config`);
  }

  getConfigByKey(key: string): Observable<any> {
    return this.http.get(`${this.baseUrl}/config/${key}`);
  }

  updateConfig(data: any): Observable<any> {
    return this.http.put(`${this.baseUrl}/config/platform`, data);
  }

  setConfig(key: string, data: any): Observable<any> {
    return this.http.put(`${this.baseUrl}/config/${key}`, data);
  }

  // Templates
  getTemplates(): Observable<any> {
    return this.http.get(`${this.baseUrl}/templates`);
  }

  listTemplates(): Observable<any> {
    return this.http.get(`${this.baseUrl}/templates`);
  }

  createTemplate(data: any): Observable<any> {
    return this.http.post(`${this.baseUrl}/templates`, data);
  }

  deleteTemplate(id: string): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/templates/${id}`);
  }

  // Audit
  getAuditLog(offset: number = 0, limit: number = 25, action?: string): Observable<any> {
    let httpParams = new HttpParams()
      .set('offset', offset.toString())
      .set('limit', limit.toString());
    if (action) httpParams = httpParams.set('action', action);
    return this.http.get(`${this.baseUrl}/audit`, { params: httpParams });
  }

  listAudit(params?: { action?: string; resource?: string; page?: number; size?: number }): Observable<any> {
    let httpParams = new HttpParams();
    if (params?.action) httpParams = httpParams.set('action', params.action);
    if (params?.resource) httpParams = httpParams.set('resource', params.resource);
    if (params?.page) httpParams = httpParams.set('page', params.page.toString());
    if (params?.size) httpParams = httpParams.set('size', params.size.toString());
    return this.http.get(`${this.baseUrl}/audit`, { params: httpParams });
  }
}
