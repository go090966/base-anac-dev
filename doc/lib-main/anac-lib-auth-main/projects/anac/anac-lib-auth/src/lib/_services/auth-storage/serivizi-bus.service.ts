import { Injectable } from '@angular/core';
import { AuthEventBusService } from '../../_shared/auth-event-bus.service';
import { EventData } from '../../_shared/event.class';

@Injectable({
  providedIn: 'root'
})
export class ServiziBusService {

  static busId = 'serviziBusData';
  protected service: any;

  constructor(
    private eventBusService: AuthEventBusService,
  ) { }

  istanceService() {
    this.eventBusService.on(ServiziBusService.busId, (data: any) => {
      this.service = data;
    });
  }
  setService(data: any) {
    this.eventBusService.emit(new EventData(ServiziBusService.busId, data));
  }

  getService() {
    return this.service;
  }

  getToken(){
    return this.getService()?.token;
  }

  deleteService() {
    this.service = null;
  }

}
