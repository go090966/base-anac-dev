
import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibUiKitModule, LoaderInterceptorService } from '@anacnpm/anac-lib-ui-kit';
import {
  APP_BASE_HREF,
  CommonModule,
  registerLocaleData,
} from '@angular/common';
import { HttpClient, HttpClientModule, HTTP_INTERCEPTORS } from '@angular/common/http';
import localeIt from '@angular/common/locales/it';
import { NgModule } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { RouterModule } from '@angular/router';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';
import { NgSelectModule } from '@ng-select/ng-select';
import {
  TranslateLoader,
  TranslateModule,
  TranslateService,
} from '@ngx-translate/core';
import { TranslateHttpLoader } from '@ngx-translate/http-loader';
import { HighlightModule } from 'ngx-highlightjs';
import { AnacCodePagModule } from 'src/app/_shared/components/anac-code-pag/anac-code-pag.module';
import { assetUrl } from 'src/single-spa/asset-url';
import { UiAlertComponent } from './ui-alert/ui-alert.component';
import { UiAvatarComponent } from './ui-avatar/ui-avatar.component';
import { UiBreadcrumbComponent } from './ui-breadcrumb/ui-breadcrumb.component';
import { UiButtonComponent } from './ui-button/ui-button.component';
import { UiCardComponent } from './ui-card/ui-card.component';
import { UiCarouselComponent } from './ui-carousel/ui-carousel.component';
import { UiChipComponent } from './ui-chip/ui-chip.component';
import { UiCollapseComponent } from './ui-collapse/ui-collapse.component';
import { UiColloutComponent } from './ui-collout/ui-collout.component';
import { UiCookieComponent } from './ui-cookie/ui-cookie.component';
import { UiDropdownComponent } from './ui-dropdown/ui-dropdown.component';
import { UiFormComponent } from './ui-form/ui-form.component';
import { UiGoUpButtonComponent } from './ui-go-up-button/ui-go-up-button.component';
import { UiModalComponent } from './ui-modal/ui-modal.component';
import { UiPaginationComponent } from './ui-pagination/ui-pagination.component';
import { UiPalettaComponent } from './ui-paletta/ui-paletta.component';
import { UiPopoverInfoComponent } from './ui-popover-info/ui-popover-info.component';
import { UiPopoverComponent } from './ui-popover/ui-popover.component';
import { UiProvaRouteComponent } from './ui-prova-route/ui-prova-route.component';
import { UiRaitingComponent } from './ui-raiting/ui-raiting.component';
import { UiRoutingModule } from './ui-routing.module';
import { UiSidebarComponent } from './ui-sidebar/ui-sidebar.component';
import { UiSliderComponent } from './ui-slider/ui-slider.component';
import { UiSpinnerComponent } from './ui-spinner/ui-spinner.component';
import { UiStepperComponent } from './ui-stepper/ui-stepper.component';
import { UiTabComponent } from './ui-tab/ui-tab.component';
import { UiTableComponent } from './ui-table/ui-table.component';
import { UiToasterComponent } from './ui-toaster/ui-toaster.component';
import { UiToggleComponent } from './ui-toggle/ui-toggle.component';
import { UiTooltipComponent } from './ui-tooltip/ui-tooltip.component';
import { UiCodeSelectionComponent } from './_ui-code-selection/ui-code-selection.component';
import { UiCardMenuComponent } from './ui-card-menu/ui-card-menu.component';
import { UiTextInputComponent } from './ui-text-input/ui-text-input.component';
import { UiDataOraInputComponent } from './ui-data-ora-input/ui-data-ora-input.component';
import { UiCheckboxComponent } from './ui-checkbox/ui-checkbox.component';
import { UiNgSelectComponent } from './ui-ng-select/ui-ng-select.component';
import { UiRadioInputComponent } from './ui-radio-input/ui-radio-input.component';
import { UiFiltroTabellaComponent } from './ui-filtro-tabella/ui-filtro-tabella.component';
import { UiFiltroDinamicoComponent } from './ui-filtro-dinamico/ui-filtro-dinamico.component';
import { UiEsempioFormComponent } from './ui-esempio-form/ui-esempio-form.component';
import { UiEsempioTabellaComponent } from './ui-esempio-tabella/ui-esempio-tabella.component';
import { UiHomeComponent } from './ui-home/ui-home.component';
import { UiAvvisoInformativoComponent } from './ui-avviso-informativo/ui-avviso-informativo.component';
import { AuthInterceptor } from '@anacnpm/anac-lib-auth';
import { UiTornaIndietroComponent } from './ui-torna-indietro/ui-torna-indietro.component';
import { UiInputNumericoComponent } from './ui-input-numerico/ui-input-numerico.component';
import { UiUploadComponent } from './ui-upload/ui-upload.component';
import { UiProgressIndicatorComponent } from './ui-progress-indicator/ui-progress-indicator.component';
import { UiAccordionComponent } from './ui-accordion/ui-accordion.component';
import { AssetUrlPipeModule } from 'src/app/_shared/pipe/asset-url.pipe.module';
import { UiRouterOutletComponent } from './ui-router-outlet/ui-router-outlet.component';
registerLocaleData(localeIt, 'it');
export function HttpLoaderFactory(http: HttpClient) {
  return new TranslateHttpLoader(http, assetUrl('../assets/i18n/'), '.json');
}

@NgModule({
  declarations: [
    UiToasterComponent,
    UiButtonComponent,
    UiPalettaComponent,
    UiModalComponent,
    UiCollapseComponent,
    UiColloutComponent,
    UiCookieComponent,
    UiSpinnerComponent,
    UiPaginationComponent,
    UiTableComponent,
    UiAlertComponent,
    UiCardComponent,
    UiCarouselComponent,
    UiDropdownComponent,
    UiStepperComponent,
    UiTabComponent,
    UiAvatarComponent,
    UiChipComponent,
    UiPopoverComponent,
    UiPopoverInfoComponent,
    UiTooltipComponent,
    UiSliderComponent,
    UiRaitingComponent,
    UiGoUpButtonComponent,
    UiToggleComponent,
    UiBreadcrumbComponent,
    UiFormComponent,
    UiProvaRouteComponent,
    UiRouterOutletComponent,
    UiSidebarComponent,
    UiCodeSelectionComponent,
    UiCardMenuComponent,
    UiTextInputComponent,
    UiDataOraInputComponent,
    UiCheckboxComponent,
    UiNgSelectComponent,
    UiRadioInputComponent,
    UiFiltroTabellaComponent,
    UiFiltroDinamicoComponent,
    UiEsempioFormComponent,
    UiEsempioTabellaComponent,
    UiHomeComponent,
    UiAvvisoInformativoComponent,
    UiTornaIndietroComponent,
    UiUploadComponent,
    UiInputNumericoComponent,
    UiProgressIndicatorComponent,
    UiAccordionComponent,
  ],
  imports: [
    CommonModule,
    AnacLibUiKitModule,
    NgSelectModule,
    NgbModule,
    FormsModule,
    HttpClientModule,
    RouterModule,
    UiRoutingModule,
    HighlightModule,
    AnacCodePagModule,
    AssetUrlPipeModule,
    // multilingua
    // adattamento per lazy loading
    TranslateModule.forChild({
      loader: {
        provide: TranslateLoader,
        useFactory: HttpLoaderFactory,
        deps: [HttpClient],
      },
      isolate: true,
    }),
  ],
  providers: [
    { provide: APP_BASE_HREF, useValue: '/' },
    { provide: HTTP_INTERCEPTORS, useClass: LoaderInterceptorService, multi: true },
    { provide: HTTP_INTERCEPTORS, useClass: AuthInterceptor, multi: true },
  ],
})
export class UiModule {
  constructor(
    private translateService: TranslateService,
    private localizationService: LocalizationService
  ) {
    // adattamento per lazy loading
    translateService.currentLang = '';
    translateService.use(this.localizationService.getLang());
  }
}
