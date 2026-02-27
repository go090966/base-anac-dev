import { AuthStorageService } from '@anacnpm/anac-lib-auth';
import { Injectable } from '@angular/core';
import { INGXLoggerConfig, NgxLoggerLevel, NGXLoggerRulesService } from 'ngx-logger';

@Injectable()
export class AnacRulesCustomisedService extends NGXLoggerRulesService {

    constructor(
        private authStorageService: AuthStorageService,
    ) {
        super();
    }

    /** If true the logger will send logs to server */
    shouldCallServer(level: NgxLoggerLevel, config: INGXLoggerConfig, message?: any | (() => any), additional?: any[]): boolean {
        const token = this.authStorageService?.getToken();
        const isValid = token && token !== '' && token !== null && token !== undefined;
        return (message && typeof message === 'string' && isValid && config.serverLoggingUrl !== null);
    }
}
