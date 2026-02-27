import { AuthStorageService } from '@anacnpm/anac-lib-auth';
import { HttpBackend, HttpRequest } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { NGXLoggerServerService, INGXLoggerMetadata, NgxLoggerLevel, INGXLoggerConfig } from 'ngx-logger';
import { ConfigService } from 'src/app/_core/services/config.service';
import { CONSTANTS } from '../constants';

@Injectable()
export class AnacLoggingCustomService extends NGXLoggerServerService {


  constructor(
    public httpBackend: HttpBackend,
    private authStorageService: AuthStorageService,
  ) {
    super(httpBackend);
  }
  /**
   * Customse the data sent to the API
   * @param metadata the data provided by NGXLogger
   * @returns the data customised
   */
  public customiseRequestBody(metadata: INGXLoggerMetadata): any {
    const body = { ...metadata } as any;
    body.project = CONSTANTS.MF_VALUENAME;
    body.feSessionId = this.authStorageService.getSessionId();
    return body;
  }
  protected override alterHttpRequest(httpRequest: HttpRequest<any>): HttpRequest<any> {
    // Alter httpRequest by adding auth token to header
    httpRequest = httpRequest.clone({
      setHeaders: {
        ['Authorization']: `Bearer ${this.authStorageService.getToken()}`,
      },
    });
    return httpRequest;
  }
}
