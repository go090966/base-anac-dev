import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HttpClient, HttpClientModule } from '@angular/common/http';
import { AnacLibInternationalizationModule } from '@anacnpm/anac-lib-language';
import { TranslateModule, TranslateLoader } from '@ngx-translate/core';
import { TranslateHttpLoader } from '@ngx-translate/http-loader';
import { assetUrl } from 'src/single-spa/asset-url';

export function HttpLoaderFactory(http: HttpClient) {
  return new TranslateHttpLoader(http, assetUrl('../assets/i18n/'), '.json');
}

@NgModule({
  declarations: [],
  imports: [
    CommonModule,
    HttpClientModule,
    AnacLibInternationalizationModule.forRoot({ locale_id: 'it-IT' }),
    TranslateModule.forRoot({
      loader: {
        provide: TranslateLoader,
        useFactory: HttpLoaderFactory,
        deps: [HttpClient]
      }
    })
  ],
  exports: [
    AnacLibInternationalizationModule,
    TranslateModule
  ]
})
export class I18nModule { }
