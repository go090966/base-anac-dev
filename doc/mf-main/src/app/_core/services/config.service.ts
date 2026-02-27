
import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { AnacAuthService } from 'src/app/_shared/_auth/anac-auth.service';
import { AnacLoggingService } from 'src/app/_shared/anac-logging/anac-logging.service';
import { environment } from 'src/environments/environment';
import { assetUrl } from 'src/single-spa/asset-url';
import { Config } from '../model/config';

@Injectable({
  providedIn: 'root',
})
export class ConfigService {
  private config = new Config();
  constructor(
    private httpClient: HttpClient,
    private loggingService: AnacLoggingService,
    private anacAuthService: AnacAuthService,
  ) {}

  public init(): Promise<any> {
    const promise = this.httpClient
      .get<Config>(this.getPathApp(environment.configFile))
      .toPromise()
      .then(async (data: Config) => {
        this.config = data;

        // set config logging
        this.loggingService.initLoggingService(this.config);
        await this.anacAuthService.init(this.config?.project, this.config?.backendAPI?.amministrazionePortaleApi);
        if (this.config?.logs === false) {
          window.console.log = () => { };
        }
      });

    return promise;
  }

  getPathApp(path: string) {
    return assetUrl(path);
  }

  public getConfig(): Config {
    return this.config;
  }
}
