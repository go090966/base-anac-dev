import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { GenericModalAnacComponent } from './generic-modal/anac-generic-modal.component';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';
import { AnacWrapperModule } from '../../_wrapper/anac-wrapper.module';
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
    GenericModalAnacComponent
  ],
  imports: [
    CommonModule,
    NgbModule,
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
  entryComponents: [
    GenericModalAnacComponent
  ],
  exports: [
    GenericModalAnacComponent
  ]
})
export class AnacLibModalModule {
  constructor(
    private translateService: TranslateService,
    private localizationService: LocalizationService
  ) {
    // adattamento per lazy loading
    translateService.currentLang = '';
    translateService.use(this.localizationService.getLang());
  }
}
