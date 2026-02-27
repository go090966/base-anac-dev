import { Injectable } from '@angular/core';
import { ActivatedRouteSnapshot, CanActivate, Router, RouterStateSnapshot, UrlTree } from '@angular/router';
import { Observable } from 'rxjs';
import { AuthBusService } from '../auth-storage/auth-bus.service';
import { AuthMappingService } from '../auth-storage/auth-mapping.service';

@Injectable({
  providedIn: 'root'
})

export class AuthGuard implements CanActivate {
  constructor(
    protected router: Router,
    private authBusService: AuthBusService,
    private authMappingService: AuthMappingService,

  ) {
  }
  canActivate(
    route: ActivatedRouteSnapshot,
    state: RouterStateSnapshot): boolean | UrlTree | Observable<boolean | UrlTree> | Promise<boolean | UrlTree> {

    // livello LoA richiesto dal MF
    let requiredLoA: string = route.data.loa ? route.data.loa : null;
    // ruoli utente da Token
    const requiredRoles: string[] = route.data.roles;
    // ltipo autenticazione da SSo nel Token
    const userAuthenticationType = this.authBusService?.getAuth()?.tokenParsed?.user_authentication_type;

    // definisce se un MF ha un livello LoA default o 2 - 3 - 4
    const isDefault = Number(requiredLoA) === 1 || !requiredLoA ? true : false;

    // controllo se requiredLoA è LDAP
    requiredLoA = this.customAnacLDAP(requiredLoA, userAuthenticationType);

    // utente autenticato
    const authenticated = this.authBusService?.getAuth()?.authenticated;

    // livello LoA ottenuto da SSo nel Token
    let anacLevel = this.authBusService?.getAuth()?.tokenParsed?.loa_iso_iec_29115;

    // controllo se sono autenticato
    if (!authenticated) {
      if (isDefault) {
        this.router.navigate(['/auth-anac/login'], {
          queryParams: {
            redirect: window.location.origin + state.url
          }
        });
        return false;
      }
      this.router.navigate(['/auth-anac/login'], {
        queryParams: {
          redirect: window.location.origin + state.url,
          loa: requiredLoA?.toString(),
        }
      });
      return false;
    }

    // controllo se sono settati i valori minimi di loa e anacLevel senno sono impostati a 1
    requiredLoA = this.checkRequiredLevel(requiredLoA);
    anacLevel = this.checkAnacLevel(anacLevel);

    // controllo il livello minimo
    if (!this.authMappingService.levelAuth(Number(anacLevel), Number(requiredLoA))) {
      this.router.navigate(['/auth-anac/unauthorized'], {
        queryParams: {
          redirect: window.location.origin + state.url,
          loa: requiredLoA?.toString(),
        }
      });
      return false;
    }


    // controllo i ruoli
    if (!requiredRoles || requiredRoles.length === 0) {
      return (true);
    } else {

      const rolesToken = this.authBusService.getRole();
      const filteredRoles = requiredRoles.filter(role => role !== 'BO' && role !== 'INT');
      if (!filteredRoles || filteredRoles.length === 0) {
        return (true);
      }
      if (!this.authMappingService.requiredRoles(rolesToken, filteredRoles)) {
        this.router.navigate(['/auth-anac/unauthorized'], {
          queryParams: {
            redirect: window.location.origin + state.url,
            role: requiredRoles.toString()
          }
        });
      }
    }
    return (true);
  }

  checkAnacLevel(anacLevel: any) {
    if (!anacLevel) {
      anacLevel = 1;
    }
    return anacLevel;
  }

  checkRequiredLevel(requiredLoA: any) {
    if (!requiredLoA || requiredLoA.length === 0) {
      requiredLoA = '1';
    }
    return requiredLoA;
  }

  /*
    di def se sono LDAP e il ruolo richiesto è default (valore 1) allora il MF richiede livello 2, altrimenti richiede livello 3,
   se il MF non richiede un ruolo di Def allora richiede quello definito (loa2-3-4)
  */
  customAnacLDAP(requiredLoA: any, customAnacLDAP: any) {
    if (customAnacLDAP &&
      (
        customAnacLDAP === 'LDAP'  // || customAnacLDAP === 'ALTRO_TIPO'
      )
      && Number(requiredLoA) === 1) {
      return 2;
    }
    if (Number(requiredLoA) === 1) {
      return 3;
    }
    return requiredLoA;
  }
}

