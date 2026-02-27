import { AuthGuard } from '@anacnpm/anac-lib-auth';
import { Injectable } from '@angular/core';
import { ActivatedRouteSnapshot, CanActivate, RouterStateSnapshot } from '@angular/router';
import { environment } from 'src/environments/environment';

@Injectable({
  providedIn: 'root',
})
export class DevBypassAuthGuard implements CanActivate {
  constructor(private authGuard: AuthGuard) {}

  canActivate(route: ActivatedRouteSnapshot, state: RouterStateSnapshot) {
    if (!environment.production) {
      const bypass = new URLSearchParams(window.location.search).get('__noauth');
      if (bypass === '1') {
        return true;
      }
    }
    return this.authGuard.canActivate(route, state);
  }
}

