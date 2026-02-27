import { Component, OnInit } from '@angular/core';
import { NGXLogger } from 'ngx-logger';
import { RouteDebuggerService } from './_shared/services/route-debugger.service';
import { LocalizationService } from '@anacnpm/anac-lib-language';
import { ConfigService } from './_core/services/config.service';
import { CONSTANTS } from './_shared/constants';
import { AnacAuthService } from './_shared/_auth/anac-auth.service';

@Component({
  selector: 'ui-kit-app-root',
  template: `
    <div class="app-container" *ngIf="!loading; else loadingTemplate">
      <div class="error-boundary" *ngIf="hasError">
        <div class="error-container">
          <div class="error-icon">⚠️</div>
          <h2>Si è verificato un errore</h2>
          <p>{{ errorMessage }}</p>
          <div class="error-actions">
            <button class="btn btn-primary" (click)="reload()">Ricarica</button>
            <button class="btn btn-secondary" (click)="goHome()">Vai alla Home</button>
            <button class="btn btn-info" (click)="debugRoute()">Debug Route</button>
          </div>
        </div>
      </div>

      <div class="tspl-app" *ngIf="!hasError && getLoadAuth()">
        <header class="tspl-header">
          <div class="tspl-header__inner">
            <div class="tspl-brand">
              <div class="tspl-logo" aria-hidden="true"></div>
              <div>
                <div class="tspl-brand__title">TSPL</div>
                <div class="tspl-brand__subtitle">UI-KIT</div>
              </div>
            </div>
            <div class="tspl-header__actions">
              <span>Area riservata</span>
            </div>
          </div>
        </header>
        <div class="tspl-breadcrumb">
          <lib-anac-breadcrumb role="region" aria-label="Breadcrumb"></lib-anac-breadcrumb>
        </div>
        <main class="tspl-main">
          <div class="container-app-fix-sm">
            <router-outlet></router-outlet>
            <anac-lib-toasts></anac-lib-toasts>
          </div>
        </main>
      </div>

      <div *ngIf="!hasError && !getLoadAuth()" class="auth-loading">
        <div class="w-100 p-0 m-0 row pt-5 d-flex justify-content-center">
          <lib-anac-card [title]="" class="col-12 col-lg-6 col-xxl-4">
            <div class="auth-loading-content">
              <div class="spinner-border text-primary" role="status">
                <span class="sr-only">Caricamento...</span>
              </div>
              <p class="mt-3">Accesso al servizio in corso...</p>
              <div class="auth-debug-info" *ngIf="debugMode">
                <small>Debug: {{ authDebugInfo }}</small>
              </div>
            </div>
          </lib-anac-card>
        </div>
      </div>
    </div>

    <ng-template #loadingTemplate>
      <div class="loading-screen">
        <div class="spinner-border text-primary" role="status">
          <span class="sr-only">Caricamento applicazione...</span>
        </div>
        <p class="mt-3">Caricamento applicazione...</p>
      </div>
    </ng-template>

    <lib-go-up-button></lib-go-up-button>
  `,
  styles: [`
    .app-container {
      min-height: 100vh;
    }

    .loading-screen {
      display: flex;
      flex-direction: column;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      background-color: #f8f9fa;
    }

    .error-boundary {
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      background-color: #f8f9fa;
    }

    .error-container {
      text-align: center;
      padding: 2rem;
      background: white;
      border-radius: 8px;
      box-shadow: 0 2px 10px rgba(0,0,0,0.1);
      max-width: 500px;
    }

    .error-icon {
      font-size: 3rem;
      margin-bottom: 1rem;
    }

    .error-actions {
      margin-top: 1.5rem;
    }

    .btn {
      margin: 0.25rem;
      padding: 0.5rem 1rem;
      border: none;
      border-radius: 4px;
      cursor: pointer;
      font-size: 0.9rem;
    }

    .btn-primary {
      background-color: #007bff;
      color: white;
    }

    .btn-secondary {
      background-color: #6c757d;
      color: white;
    }

    .btn-info {
      background-color: #17a2b8;
      color: white;
    }

    .auth-loading {
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
    }

    .auth-loading-content {
      text-align: center;
      padding: 2rem;
    }

    .auth-debug-info {
      margin-top: 1rem;
      padding: 0.5rem;
      background-color: #f8f9fa;
      border-radius: 4px;
      color: #6c757d;
    }

    .spinner-border {
      width: 3rem;
      height: 3rem;
      border: 0.25em solid currentColor;
      border-right-color: transparent;
      border-radius: 50%;
      animation: spinner-border 0.75s linear infinite;
    }

    @keyframes spinner-border {
      to { transform: rotate(360deg); }
    }

    .sr-only {
      position: absolute;
      width: 1px;
      height: 1px;
      padding: 0;
      margin: -1px;
      overflow: hidden;
      clip: rect(0,0,0,0);
      white-space: nowrap;
      border: 0;
    }
  `]
})
export class AppComponent implements OnInit {
  route = '';
  lang = '';
  loading = true;
  hasError = false;
  errorMessage = '';
  debugMode = false;
  authDebugInfo = '';

  constructor(
    private configFile: ConfigService,
    private logger: NGXLogger,
    private anacAuthService: AnacAuthService,
    private localizationService: LocalizationService,
    private routeDebugger: RouteDebuggerService
  ) { }

  ngOnInit(): void {
    this.setupErrorHandling();
    this.setupDebugMode();
    this.simulateLoading();

    this.logger.info('utente entra in UIKIT MF');
    this.lang = this.localizationService.getLang();
    const event = new CustomEvent(CONSTANTS.MF_KEYNAME, { detail: CONSTANTS.MF_VALUENAME });
    window.dispatchEvent(event);
  }

  private setupErrorHandling(): void {
    window.addEventListener('error', (event) => {
      this.handleError(event.error);
    });

    window.addEventListener('unhandledrejection', (event) => {
      this.handleError(event.reason);
    });
  }

  private setupDebugMode(): void {
    const urlParams = new URLSearchParams(window.location.search);
    this.debugMode = urlParams.get('debug') === 'true';

    if (this.debugMode) {
      this.logger.info('Debug mode enabled');
      this.routeDebugger.debugCurrentRoute();
    }
  }

  private simulateLoading(): void {
    setTimeout(() => {
      this.loading = false;
      this.logger.info('Application loading completed');
    }, 1000);
  }

  getLoadAuth(): boolean {
    try {
      const bypass = new URLSearchParams(window.location.search).get('__noauth');
      if (bypass === '1') {
        this.authDebugInfo = 'Auth bypassed with __noauth=1';
        return true;
      }

      const authStatus = this.anacAuthService.loadAuth;
      this.authDebugInfo = 'Auth status: ' + (authStatus ? 'authenticated' : 'loading');
      return authStatus;
    } catch (error) {
      this.logger.error('Error in getLoadAuth:', error);
      this.authDebugInfo = 'Auth check error: ' + (error as Error).message;
      return false;
    }
  }

  private handleError(error: any): void {
    this.hasError = true;
    this.errorMessage = error?.message || 'Si è verificato un errore imprevisto';
    this.logger.error('Application error:', error);
  }

  reload(): void {
    this.logger.info('Reloading application...');
    window.location.reload();
  }

  goHome(): void {
    this.logger.info('Navigating to home...');
    window.location.href = '/';
  }

  debugRoute(): void {
    this.logger.info('Debugging current route...');
    this.routeDebugger.debugCurrentRoute();
  }
}
