import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ChatService {
  private baseUrl = '/api/rag';

  constructor(private http: HttpClient) {}

  chat(collectionId: string, messages: { role: string; content: string }[]): Observable<any> {
    return this.http.post(`${this.baseUrl}/chat`, {
      collection_id: collectionId,
      messages,
      stream: false,
    });
  }

  retrieve(collectionId: string, query: string): Observable<any> {
    return this.http.post(`${this.baseUrl}/retrieve`, {
      collection_id: collectionId,
      messages: [{ role: 'user', content: query }],
    });
  }
}
