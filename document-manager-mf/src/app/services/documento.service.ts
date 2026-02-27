import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { map } from 'rxjs/operators';
import { environment } from '../../environments/environment';
import { Documento, DocumentoRequest, ApiResponse } from '../models/documento.model';

@Injectable({
    providedIn: 'root'
})
export class DocumentoService {
    private apiUrl = `${environment.apiUrl}/documenti`;

    constructor(private http: HttpClient) { }

    getAll(): Observable<Documento[]> {
        return this.http.get<ApiResponse<Documento[]>>(this.apiUrl)
            .pipe(map(response => response.data));
    }

    getById(id: number): Observable<Documento> {
        return this.http.get<ApiResponse<Documento>>(`${this.apiUrl}/${id}`)
            .pipe(map(response => response.data));
    }

    create(request: DocumentoRequest): Observable<Documento> {
        return this.http.post<ApiResponse<Documento>>(this.apiUrl, request)
            .pipe(map(response => response.data));
    }

    update(id: number, request: DocumentoRequest): Observable<Documento> {
        return this.http.put<ApiResponse<Documento>>(`${this.apiUrl}/${id}`, request)
            .pipe(map(response => response.data));
    }

    delete(id: number): Observable<void> {
        return this.http.delete<ApiResponse<void>>(`${this.apiUrl}/${id}`)
            .pipe(map(() => undefined));
    }

    getByStato(stato: string): Observable<Documento[]> {
        return this.http.get<ApiResponse<Documento[]>>(`${this.apiUrl}/stato/${stato}`)
            .pipe(map(response => response.data));
    }

    getByCategoria(categoria: string): Observable<Documento[]> {
        return this.http.get<ApiResponse<Documento[]>>(`${this.apiUrl}/categoria/${categoria}`)
            .pipe(map(response => response.data));
    }

    search(titolo: string): Observable<Documento[]> {
        const params = new HttpParams().set('titolo', titolo);
        return this.http.get<ApiResponse<Documento[]>>(`${this.apiUrl}/search`, { params })
            .pipe(map(response => response.data));
    }
}