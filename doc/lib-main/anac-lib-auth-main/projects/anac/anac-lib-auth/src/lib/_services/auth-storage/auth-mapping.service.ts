import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class AuthMappingService {

  levelAuth(levelUser: any, requiredLevel: any) {

    if (levelUser < Number(requiredLevel)) {
      return false;
    }
    return true;
  }

  requiredRoles(userRoles: any, requiredRoles: any) {
    const roleAccess = userRoles.some(role => requiredRoles.indexOf(role) >= 0);
    return roleAccess;
  }

}
