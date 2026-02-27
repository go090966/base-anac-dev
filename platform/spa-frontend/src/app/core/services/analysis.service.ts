import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class AnalysisService {
  private baseUrl = '/api/analysis';

  constructor(private http: HttpClient) {}

  compliance(collectionId: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/compliance`, { collection_id: collectionId });
  }

  bilancio(collectionId: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/bilancio`, { collection_id: collectionId });
  }

  schemaEval(collectionId: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/schema-eval`, { collection_id: collectionId });
  }

  aiSummary(collectionId: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/ai-summary`, { collection_id: collectionId });
  }
}
