import { ErrorHandler, Injectable, Injector } from '@angular/core';
import { NGXLogger } from 'ngx-logger';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';

@Injectable({
  providedIn: 'root'
})
export class GlobalErrorHandler implements ErrorHandler {
  constructor(private injector: Injector) {}

  handleError(error: any): void {
    const logger = this.injector.get(NGXLogger);
    const toastService = this.injector.get(AnacLibToastService);

    console.error('Global Error Handler:', error);
    logger.error('Global Error Handler:', error);

    const message = error?.message || 'Si è verificato un errore imprevisto';

    if (toastService && typeof toastService.alertToast === 'function') {
      toastService.alertToast(message);
    }

    if (error?.stack) {
      logger.error('Stack trace:', error.stack);
    }
  }
}
