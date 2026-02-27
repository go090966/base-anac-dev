import { Injectable } from '@angular/core';
import { Router } from '@angular/router';
import { CookieService } from 'ngx-cookie-service';
import { ConstantsIAM } from '../../_models/constants';
import { User } from '../../_models/user';
import { AuthBusService } from './auth-bus.service';
import { CryptoService } from './crypto.service';
import { ServiziBusService } from './serivizi-bus.service';

@Injectable({
  providedIn: 'root'
})

export class AuthStorageService {

  static pathLogin = '/auth-anac/login';
  static pathLogout = '/auth-anac/logout';
  private user: any = null;
  public config = {};

  constructor(
    private router: Router,
    private cryptoService: CryptoService,
    private cookieService: CookieService,
    private authBusService: AuthBusService,
    private serviziBusService: ServiziBusService,
  ) {

  }


  /*
    SESSION_ID preso dalla sessione keycloak
     console.log('writeSessionId', this.authBusService.getAuth()?.sessionId);
   */
  public writeSessionId() {

    const sessionId = this.authBusService.getAuth()?.sessionId;
    this.cookieService.set(
      ConstantsIAM.frontendSessionId,
      this.cryptoService?.encryptUsingAES256(sessionId, this.config),
      1,
      '/',
      null,
      true,
      'Strict'
    );
  }
  public getSessionId(): any {
    return this.authBusService.getAuth()?.sessionId;
    // if (this.getCookie(ConstantsIAM.frontendSessionId)) {
    //   return (this.cryptoService?.decryptUsingAES256(this.getCookie(ConstantsIAM.frontendSessionId), this.config));
    // } else {
    //   this.writeSessionId();
    //   return (this.cryptoService?.decryptUsingAES256(this.getCookie(ConstantsIAM.frontendSessionId), this.config));
    // }
  }

  getCookie(prop: any) {
    return this.cookieService.get(prop);
  }

  private removeSessionId() {
    this.cookieService.delete(ConstantsIAM.frontendSessionId);
  }

  randomNumber(): string {
    const crypto = window.crypto;
    const array = new Uint32Array(1);
    crypto.getRandomValues(array); // Compliant for security-sensitive use cases
    const random = crypto.getRandomValues(array)[0];
    return random?.toString() ? random?.toString() : 'random_ANAC_SESSION_015196109';
  }

  writeUser(userToken) {
    this.user = new User();
    this.user.nome = userToken?.firstName;
    this.user.cognome = userToken?.lastName;
    this.user.email = userToken?.email;
    return this.user;
  }

  private getUserFromStorage(): any {
    const istance = this.authBusService.getAuth();
    return istance?.profile;
  }

  public getUser(): any {
    return this.getUserFromStorage();
  }

  public clearAuthData() {
    this.removeSessionId();
    this.authBusService.deleteAuth();
    this.serviziBusService.deleteService();
    this.clearCache();
  }

  public clearCache() {
    this.user = null;
  }

  public getToken(): string {
    return this.serviziBusService?.getToken();
  }

  public getRole() {
    return this.authBusService.getRole();
  }

  public getRoleBO() {
    return this.authBusService?.getRoleBO();
  }

  public getRoleINT() {
    return this.authBusService?.getRoleINT();
  }

  public hasBoRole(): boolean {
    const roleBo = this.getRoleBO();
    return roleBo && roleBo?.length > 0;
  }

  public hasIntRole(): boolean {
    const roleInt = this.getRoleINT();
    return roleInt && roleInt?.length > 0;
  }

  public isLogged(): boolean {
    return this.authBusService.getAuth()?.authenticated;
  }

  public loginPage(path?: string) {
    try {
      if (path) {
        this.router.navigate([path]);
      } else {
        this.router.navigate([AuthStorageService.pathLogin]);
      }

    } catch (error) {
      console.error('loginError: ', error);
    }
  }

  public logoutPage(path?: string) {
    try {
      if (path) {
        this.router.navigate([path]);
      } else {
        this.router.navigate([AuthStorageService.pathLogout]);
      }
    } catch (error) {
      console.error('logoutError: ', error);
    }
  }

}
