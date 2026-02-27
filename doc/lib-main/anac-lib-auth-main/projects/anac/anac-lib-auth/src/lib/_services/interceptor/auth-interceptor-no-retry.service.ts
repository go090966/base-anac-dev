import {
  HttpErrorResponse, HttpEvent, HttpHandler, HttpHeaders, HttpInterceptor, HttpRequest
} from '@angular/common/http';

import { Injectable } from '@angular/core';
import { Router } from '@angular/router';
import { Observable, throwError } from 'rxjs';
import { catchError } from 'rxjs/operators';
import { ServiziBusService } from '../auth-storage/serivizi-bus.service';
import { AuthStorageService } from '../auth-storage/auth-storage.service';

@Injectable()
export class AuthInterceptorNoRetry implements HttpInterceptor {
  constructor(
    private serviziBusService: ServiziBusService,
    private router: Router,
    private authStorageService: AuthStorageService
  ) { }

  intercept(req: HttpRequest<any>, next: HttpHandler): Observable<HttpEvent<any>> {
    console.log('[AUTH_INTERCEPTOR_NO_RETRY] intercept request');
    let authReq = req.clone({
      headers: new HttpHeaders({
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
      })
    });
    authReq = this.addAuthToken(req);
    return next.handle(authReq).pipe(catchError(error => {

      if (error instanceof HttpErrorResponse && error.status === 401) {
        console.log('ServerError: 401 ');
        setTimeout(() => {
          this.router.navigate(['/auth-anac/unauthorized']);
        }, 50);
        return throwError(error);
      } else if (error instanceof HttpErrorResponse && error.status === 403) {
        console.log('ServerError: 403 / Forbidden ');
        setTimeout(() => {
          this.router.navigate(['/auth-anac/unauthorized']);
        }, 50);
        return throwError(error);
      } else {
        return throwError(error);
      }
    }));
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
