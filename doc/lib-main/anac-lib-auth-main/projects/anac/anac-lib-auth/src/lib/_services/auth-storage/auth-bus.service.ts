import { Injectable } from '@angular/core';
import { AuthEventBusService } from '../../_shared/auth-event-bus.service';
import { EventData } from '../../_shared/event.class';

@Injectable({
  providedIn: 'root'
})
export class AuthBusService {

  static busId = 'authBusData';
  static BO_ROLE = 'BO';
  static INT_ROLE = 'INT';
  protected auth: any;

  constructor(
    private eventBusService: AuthEventBusService,
  ) { }

  istanceAuth() {
    this.eventBusService.on(AuthBusService.busId, (data: any) => {
      this.auth = data;
    });
  }
  setAuth(data: any) {
    this.eventBusService.emit(new EventData(AuthBusService.busId, data));
  }

  getAuth() {
    return this.auth;
  }

  getRole() {
    const roleAccount = this.getAuth()?.resourceAccess?.account?.roles?.length ? this.getAuth()?.resourceAccess?.account?.roles : [];
    const realmAccess = this.getAuth()?.realmAccess?.roles?.length ? this.getAuth()?.realmAccess?.roles : [];
    const rolesToken = [...realmAccess, ...roleAccount];
    return rolesToken;
  }

  getRoleBO(){
    return this.getRole().filter( r => r === AuthBusService.BO_ROLE);
  }

  getRoleINT(){
    return this.getRole().filter( r => r === AuthBusService.INT_ROLE);
  }

  deleteAuth() {
    this.auth = null;
  }

}
