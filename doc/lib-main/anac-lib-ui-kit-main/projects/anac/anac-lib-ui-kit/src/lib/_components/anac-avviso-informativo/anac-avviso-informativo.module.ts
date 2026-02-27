import { LocalizationService } from '@anacnpm/anac-lib-language';
import { CommonModule } from '@angular/common';
import { HttpClient } from '@angular/common/http';
import { NgModule } from '@angular/core';
import { TranslateLoader, TranslateModule, TranslateService } from '@ngx-translate/core';
import { TranslateHttpLoader } from '@ngx-translate/http-loader';
import { AnacWrapperModule } from './../../_wrapper/anac-wrapper.module';
import { AnacAvvisoInformativoComponent } from './anac-avviso-informativo/anac-avviso-informativo.component';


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
    AnacAvvisoInformativoComponent
  ],
  imports: [
    CommonModule,
    AnacWrapperModule,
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
    AnacAvvisoInformativoComponent
  ]
})
export class AnacAvvisoInformativoModule {
  constructor(
    private translateService: TranslateService,
    private localizationService: LocalizationService
  ) {
    // adattamento per lazy loading
    translateService.currentLang = '';
    translateService.use(this.localizationService.getLang());
  }
}
