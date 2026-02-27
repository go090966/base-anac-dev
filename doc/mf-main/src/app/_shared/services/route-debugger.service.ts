import { Injectable } from '@angular/core';
import { NavigationEnd, Router } from '@angular/router';
import { NGXLogger } from 'ngx-logger';
import { filter } from 'rxjs/operators';

@Injectable({
  providedIn: 'root'
})
export class RouteDebuggerService {
  constructor(
    private router: Router,
    private logger: NGXLogger
  ) {
    this.setupRouteLogging();
  }

  private setupRouteLogging(): void {
    this.router.events
      .pipe(filter(event => event instanceof NavigationEnd))
      .subscribe((event: NavigationEnd) => {
        this.logger.info('Navigation completed:', {
          url: event.url,
          urlAfterRedirects: event.urlAfterRedirects
        });
      });

    this.router.events.subscribe(event => {
      this.logger.debug('Router event:', event);
    });
  }

  debugCurrentRoute(): void {
    const currentUrl = this.router.url;
    const currentRoute = this.router.routerState.snapshot;
    
    this.logger.info('Current route debug info:', {
      url: currentUrl,
      root: currentRoute.root,
      firstChild: currentRoute.root.firstChild,
      data: currentRoute.root.data,
      params: currentRoute.root.params
    });
  }
}