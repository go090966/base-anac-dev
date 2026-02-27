import {
  HttpErrorResponse, HttpEvent, HttpHandler, HttpHeaders, HttpInterceptor, HttpRequest
} from '@angular/common/http';

import { Injectable } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, throwError, timer } from 'rxjs';
import { catchError, mergeMap, retryWhen, switchMap, take } from 'rxjs/operators';
import { AuthStorageService } from '../auth-storage/auth-storage.service';
import { ServiziBusService } from '../auth-storage/serivizi-bus.service';

@Injectable()
export class AuthInterceptor implements HttpInterceptor {


  constructor(
    private serviziBusService: ServiziBusService,
    private router: Router,
    private authStorageService: AuthStorageService
  ) { }

  intercept(req: HttpRequest<any>, next: HttpHandler): Observable<HttpEvent<any>> {
    console.log('[AUTH_INTERCEPTOR_LIB] intercept request ', req);
    // console.trace();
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
        mergeMap((error, count) => {
          console.error('[AUTH_INTERCEPTOR_LIB] error: ', error);
          if (error instanceof HttpErrorResponse && error.status === 401) {
            if (count === 0) { // Effettua un solo retry
              return timer(500).pipe(
                switchMap(() => {
                  console.error('[AUTH_INTERCEPTOR_LIB] retry error: ', error);
                  req = this.addAuthToken(authReq);
                  return next.handle(req);
                })
              );
            } else {
              console.error('[AUTH_INTERCEPTOR_LIB]  Max retry attempts reached');
              return throwError(error);
            }
          } else {
            console.error('[AUTH_INTERCEPTOR_LIB]  throwError');
            return throwError(error);
          }
        }),
        take(2) // Il primo tentativo originale + 1 retry
      )),
      catchError(error => {
        console.error('Returning caught observable');  // Questo ora verrà stampato solo dopo il retry fallito
        if (error instanceof HttpErrorResponse && error.status === 401) {
          setTimeout(() => {
            console.log('[AUTH_INTERCEPTOR_LIB] ServerError: 401 ');
            this.router.navigate(['/auth-anac/unauthorized']);
          }, 50);
        } else if (error instanceof HttpErrorResponse && error.status === 403) {
          console.log('[AUTH_INTERCEPTOR_LIB]  ServerError: 403 / Forbidden ');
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
          sessionId: `${sessionId}`
        }
      });
      return reqToken;
    }
    return req;
  }

}
