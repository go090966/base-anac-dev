import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacHelpComponent } from './anac-help/anac-help.component';
import { AnacHelpEstesoComponent } from './anac-help-esteso/anac-help-esteso.component';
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
    AnacHelpComponent,
    AnacHelpEstesoComponent
  ],
  imports: [
    CommonModule,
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
    AnacHelpComponent,
    AnacHelpEstesoComponent
  ]
})
export class AnacHelpModule {
  constructor(
    private translateService: TranslateService,
    private localizationService: LocalizationService
  ) {
    // adattamento per lazy loading
    translateService.currentLang = '';
    translateService.use(this.localizationService.getLang());
  }
 }
