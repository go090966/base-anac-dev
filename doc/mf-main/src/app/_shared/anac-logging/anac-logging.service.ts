import { Injectable } from '@angular/core';
import { NGXLogger } from 'ngx-logger';

@Injectable({
  providedIn: 'root'
})
export class AnacLoggingService {

  constructor(
    private loggingService: NGXLogger
  ) { }

  public initLoggingService(config: any) {

    this.loggingService.updateConfig(
      {
        serverLoggingUrl: config.logging.serverUrl, // Replace with YOUR API
        level: config.logging.level,
        serverLogLevel: config.logging.level,
        disableConsoleLogging:  config.logging.disableConsoleLogging
      });
  }
}
