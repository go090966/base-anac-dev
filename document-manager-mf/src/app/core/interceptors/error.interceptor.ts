import { Injectable } from '@angular/core';
import {
    HttpInterceptor,
    HttpRequest,
    HttpHandler,
    HttpEvent,
    HttpErrorResponse
} from '@angular/common/http';
import { Observable, throwError } from 'rxjs';
import { catchError } from 'rxjs/operators';

/**
 * Interceptor per la gestione globale degli errori HTTP.
 * Intercetta le risposte di errore e le gestisce in modo centralizzato.
 */
@Injectable()
export class ErrorInterceptor implements HttpInterceptor {

    intercept(request: HttpRequest<any>, next: HttpHandler): Observable<HttpEvent<any>> {
        return next.handle(request).pipe(
            catchError((error: HttpErrorResponse) => {
                // Let external API errors pass through unmodified
                // so component-level handlers can read the original error body
                if (request.url.includes('/transparency/') ||
                    request.url.includes(':18081') ||
                    request.url.includes(':18082') ||
                    request.url.includes(':9003')) {
                    return throwError(() => error);
                }

                let errorMessage = 'Si è verificato un errore sconosciuto';

                if (error.error instanceof ErrorEvent) {
                    // Errore client-side (network, parsing, etc.)
                    errorMessage = `Errore: ${error.error.message}`;
                    console.error('Errore client-side:', error.error);
                } else {
                    // Errore server-side
                    switch (error.status) {
                        case 0:
                            errorMessage = 'Impossibile connettersi al server. Verificare la connessione di rete.';
                            break;
                        case 400:
                            errorMessage = error.error?.message || 'Richiesta non valida';
                            break;
                        case 401:
                            errorMessage = 'Sessione scaduta. Effettuare nuovamente il login.';
                            // Qui si potrebbe reindirizzare al login
                            break;
                        case 403:
                            errorMessage = 'Accesso negato. Non si dispone dei permessi necessari.';
                            break;
                        case 404:
                            errorMessage = 'Risorsa non trovata';
                            break;
                        case 409:
                            errorMessage = error.error?.message || 'Conflitto di dati';
                            break;
                        case 422:
                            errorMessage = 'Dati non validi. Verificare i campi inseriti.';
                            break;
                        case 500:
                            errorMessage = 'Errore interno del server. Riprova più tardi.';
                            break;
                        case 503:
                            errorMessage = 'Servizio temporaneamente non disponibile.';
                            break;
                        default:
                            errorMessage = `Errore ${error.status}: ${error.message}`;
                    }
                    console.error(`Errore server-side: ${error.status}`, error.error);
                }

                // Aggiungi il messaggio all'errore per poterlo usare nei componenti
                const enrichedError = new Error(errorMessage);
                (enrichedError as any).originalError = error;
                (enrichedError as any).status = error.status;

                return throwError(() => enrichedError);
            })
        );
    }
}
