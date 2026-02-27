import { CommonModule } from '@angular/common';
import { NgModule } from '@angular/core';
import { RouterModule } from '@angular/router';
import { AnacCardMenuComponent } from './anac-card-menu/anac-card-menu.component';
import { AnacCardComponent } from './anac-card/anac-card.component';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';
import { LocalizationService } from '@anacnpm/anac-lib-language';
import { HttpClient } from '@angular/common/http';
import { TranslateModule, TranslateLoader, TranslateService } from '@ngx-translate/core';
import { TranslateHttpLoader } from '@ngx-translate/http-loader';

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
    AnacCardComponent,
    AnacCardMenuComponent
  ],
  imports: [
    CommonModule,
    RouterModule,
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
    AnacCardComponent,
    AnacCardMenuComponent
  ]
})
export class AnacCardModule {
  constructor(
    private translateService: TranslateService,
    private localizationService: LocalizationService
  ) {
    // adattamento per lazy loading
    translateService.currentLang = '';
    translateService.use(this.localizationService.getLang());
  }
}
