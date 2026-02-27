import { LocalizationService } from '@anacnpm/anac-lib-language';
import { CommonModule, registerLocaleData } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import localeIt from '@angular/common/locales/it';
import { NgModule } from '@angular/core';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';
import { TranslateLoader, TranslateModule, TranslateService } from '@ngx-translate/core';

import { AnacPaginationModule } from '../anac-pagination/anac-pagination.module';
import { AnacTableComponent } from './anac-table/anac-table.component';
import { TranslateHttpLoader } from '@ngx-translate/http-loader';
registerLocaleData(localeIt, 'it');

function HttpLoaderFactory(http: HttpClient) {
  return new TranslateHttpLoader(http, assetUrl('../assets/i18n/'), '.json');
}

function assetUrl(url: string): string {
  // @ts-ignore
  const publicPath = __webpack_public_path__;
  const publicPathSuffix = publicPath.endsWith('/') ? '' : '/';
  const urlPrefix = url.startsWith('/') ? '' : '/';
  return `${publicPath}${publicPathSuffix}assets${urlPrefix}${url}`;
}


@NgModule({
  declarations: [
    AnacTableComponent
  ],
  imports: [
    CommonModule,
    AnacPaginationModule,
    NgbModule,
    TranslateModule.forChild({
      loader: {
        provide: TranslateLoader,
        useFactory: HttpLoaderFactory,
        deps: [HttpClient],
      },
      isolate: true,
    }),
  ],
  exports: [
    AnacTableComponent
  ]
})
export class AnacTableModule {
  constructor(
    private translateService: TranslateService,
    private localizationService: LocalizationService
  ) {
    // adattamento per lazy loading
    translateService.currentLang = '';
    translateService.use(this.localizationService.getLang());
  }
}
