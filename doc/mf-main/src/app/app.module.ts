import { AnacLibAuthModule, AuthInterceptor } from '@anacnpm/anac-lib-auth';
import { AnacLibUiKitModule, LoaderInterceptorService } from '@anacnpm/anac-lib-ui-kit';
import { APP_BASE_HREF, registerLocaleData } from '@angular/common';
import { HttpClientModule, HTTP_INTERCEPTORS } from '@angular/common/http';
import { APP_INITIALIZER, ErrorHandler, NgModule } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { BrowserModule } from '@angular/platform-browser';
import { HIGHLIGHT_OPTIONS } from 'ngx-highlightjs';
import { AppRoutingModule } from './app-routing.module';
import { AppComponent } from './app.component';
import { ContentComponent } from './_core/components/content/content.component';
import { AnacDettaglioConfigurazioneComponent } from './_core/components/dettaglio-configurazione/anac-dettaglio-configurazione.component';
import { EmptyRouteComponent } from './_core/components/empty-route/empty-route.component';
import { ConfigService } from './_core/services/config.service';
import { AnacLoggingModule } from './_shared/anac-logging/anac-logging.module';
import { AnacCodePagModule } from './_shared/components/anac-code-pag/anac-code-pag.module';
import { CONSTANTS } from './_shared/constants';
import { GlobalErrorHandler } from './_shared/error-handler/global-error-handler.service';
import { I18nModule } from './_shared/i18n/i18n.module';
import { RouteDebuggerService } from './_shared/services/route-debugger.service';
import localeIt from '@angular/common/locales/it';
import { PageNotFoundComponent } from './_core/components/page-not-found/page-not-found.component';
registerLocaleData(localeIt, 'it');

export function appInit(appConfigService: ConfigService) {
  return () => appConfigService.init();
}

@NgModule({
  declarations: [
    AppComponent,
    EmptyRouteComponent,
    ContentComponent,
    AnacDettaglioConfigurazioneComponent,
    PageNotFoundComponent,
  ],
  imports: [
    BrowserModule,
    AppRoutingModule,
    FormsModule,
    HttpClientModule,
    AnacCodePagModule,
    AnacLibUiKitModule,
    // multilingua
    I18nModule,
    AnacLoggingModule,
    AnacLibAuthModule,
  ],
  providers: [
    { provide: APP_BASE_HREF, useValue: '/' },
    { provide: APP_INITIALIZER, useFactory: appInit, multi: true, deps: [ConfigService] },
    { provide: HTTP_INTERCEPTORS, useClass: LoaderInterceptorService, multi: true },
    { provide: HTTP_INTERCEPTORS, useClass: AuthInterceptor, multi: true },
    { provide: ErrorHandler, useClass: GlobalErrorHandler },
    RouteDebuggerService,

    {
      provide: HIGHLIGHT_OPTIONS,
      useValue: {
        fullLibraryLoader: () => import('highlight.js'),
      },
    }

  ],
  bootstrap: [AppComponent],
})
export class AppModule {
  constructor() {
    sessionStorage.setItem(CONSTANTS.MF_KEYNAME, CONSTANTS.MF_VALUENAME);
  }
}