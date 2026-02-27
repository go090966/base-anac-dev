import {
  HttpErrorResponse,
  HttpEvent, HttpHandler, HttpHeaders, HttpInterceptor, HttpRequest
} from '@angular/common/http';

import { Injectable } from '@angular/core';
import { Observable, throwError } from 'rxjs';
import { catchError } from 'rxjs/operators';
import { AuthStorageService } from '../auth-storage/auth-storage.service';
import { ServiziBusService } from '../auth-storage/serivizi-bus.service';

@Injectable()
export class AuthInterceptorEvent implements HttpInterceptor {
  private readonly interceptorId = 'AuthInterceptorEvent'; // Identificatore univoco
  constructor(
    private serviziBusService: ServiziBusService,
    private authStorageService: AuthStorageService
  ) { }

  intercept(req: HttpRequest<any>, next: HttpHandler): Observable<HttpEvent<any>> {
    console.log('[AUTH_INTERCEPTOR_EVENT] intercept request');
    let authReq = req.clone({
      headers: new HttpHeaders({
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*',
        'X-Interceptor-Id': this.interceptorId // Aggiungi l'identificatore univoco
      })
    });
    authReq = this.addAuthToken(req);
    return next.handle(authReq).pipe(catchError(error => {
      if (error instanceof HttpErrorResponse && error.status === 401) {
        const event = new CustomEvent('AuthInterceptorEvent', {
          detail: { message: '401' }
        });
        window.dispatchEvent(event);
        return;
      } else if (error instanceof HttpErrorResponse && error.status === 403) {
        const event = new CustomEvent('AuthInterceptorEvent', {
          detail: { message: '403' }
        });
        window.dispatchEvent(event);
        return;
      }
      return throwError(error);
    }));
  }

  /* USAGE EVENT */
  /*
  ngOnInit() {
    window.addEventListener('AuthInterceptorEvent', this.handleCustomEventInterceptor.bind(this));
  }

  handleCustomEventInterceptor(event: any){
    console.log('Evento ricevuto in MF:', event?.detail);
  }

  ngOnDestroy() {
      window.removeEventListener('AuthInterceptorEvent', this.handleCustomEventInterceptor.bind(this));
  }
  */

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
          'X-Interceptor-Id': this.interceptorId // Aggiungi l'identificatore univoco
        }
      });
      return reqToken;
    }

    return req;
  }

}
