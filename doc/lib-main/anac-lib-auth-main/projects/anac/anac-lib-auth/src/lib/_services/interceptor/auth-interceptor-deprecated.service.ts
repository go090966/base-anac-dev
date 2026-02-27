import {
  HttpErrorResponse, HttpEvent, HttpHandler, HttpHeaders, HttpInterceptor, HttpRequest
} from '@angular/common/http';

import { Injectable } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, throwError, timer } from 'rxjs';
import { catchError, concatMap, mergeMap, retryWhen } from 'rxjs/operators';
import { AuthStorageService } from '../auth-storage/auth-storage.service';
import { ServiziBusService } from '../auth-storage/serivizi-bus.service';

@Injectable()
export class AuthInterceptorDeprecated implements HttpInterceptor {

  retry = 0;
  constructor(
    private serviziBusService: ServiziBusService,
    private router: Router,
    private authStorageService: AuthStorageService
  ) { }

  intercept(req: HttpRequest<any>, next: HttpHandler): Observable<HttpEvent<any>> {
    console.log('[AUTH_INTERCEPTOR_DEPRECATED] intercept request');

    let authReq = null;
    if (req.headers === null) {
      authReq = req.clone({
        headers: new HttpHeaders({
          'Content-Type': 'application/json'
        })
      });
    } else {
      authReq = req.clone();
    }

    req = this.addAuthToken(authReq);
    return next.handle(req).pipe(
      retryWhen(errors => errors.pipe(
        concatMap((error, count) => {
          if (error instanceof HttpErrorResponse && error.status === 401) {
            return timer(500).pipe( // crea un osservabile che emette un valore dopo tot tempo
              mergeMap(() => {
                this.retry += 1;
                req = this.addAuthToken(authReq);
                return next.handle(req);
              }) // esegue la richiesta dopo il ritardo
            );

          } else {
            return throwError(error);
          }
        })
      )),
      catchError(error => {
        if (error instanceof HttpErrorResponse && error.status === 401) {
          setTimeout(() => {
            console.log('[AUTH] ServerError: 401 ');
            this.router.navigate(['/auth-anac/unauthorized']);
          }, 50);
        } else if (error instanceof HttpErrorResponse && error.status === 403) {
          console.log('[AUTH] ServerError: 403 / Forbidden ');
          setTimeout(() => {
            this.router.navigate(['/auth-anac/unauthorized']);
          }, 50);
        }
        return throwError(error);
      })
    );
  }

  /**
   * Torna una richiesta con il token di autenticazione inserito
   * @param req Http request
   */
  private addAuthToken(req: HttpRequest<any>): HttpRequest<any> {

    // imposto Token Pubblico del Client Frontend
    const token = this.serviziBusService?.getToken();

    // assegno il token se esiste il token pubblico e non chiamo gli assets
    if (token && !req.url.includes('/assets/')) {
      // recupero sessionId
      const sessionId = this.authStorageService.getSessionId();
      const reqToken = req.clone({
        setHeaders: {
          Authorization: `Bearer ${token}`,
          sessionId: `${sessionId}`,
          retry: `${this.retry}`
        }
      });
      return reqToken;
    }
    return req;
  }

}
