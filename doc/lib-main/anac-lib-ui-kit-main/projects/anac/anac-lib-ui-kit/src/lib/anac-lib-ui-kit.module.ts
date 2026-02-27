import { CommonModule } from '@angular/common';
import { NgModule } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';
import { AnacAvatarModule } from './_components/anac-avatar/anac-avatar.module';
import { AnacAvvisoInformativoModule } from './_components/anac-avviso-informativo/anac-avviso-informativo.module';
import { AnacBreadcrumbModule } from './_components/anac-breadcrumb/anac-breadcrumb.module';
import { AnacButtonModule } from './_components/anac-button/anac-button.module';
import { AnacCardModule } from './_components/anac-card/anac-card.module';
import { AnacCarouselModule } from './_components/anac-carousel/anac-carousel.module';
import { AnacChipModule } from './_components/anac-chip/anac-chip.module';
import { AnacCookieModule } from './_components/anac-cookie/anac-cookie.module';
import { AnacDropdownModule } from './_components/anac-dropdown/anac-dropdown.module';
import { AnacFiltriDinamiciModule } from './_components/anac-filtri-dinamici/anac-filtri-dinamici.module';
import { AnacGoUpButtonModule } from './_components/anac-go-up-button/anac-go-up-button.module';
import { AnacHelpModule } from './_components/anac-help/anac-help.module';
import { AnacLibModalModule } from './_components/anac-modal/anac-modal.module';
import { AnacPageNotFoundModule } from './_components/anac-page-not-found/anac-page-not-found.module';
import { AnacPaginationModule } from './_components/anac-pagination/anac-pagination.module';
import { AnacPopoverInfoModule } from './_components/anac-popover-info/anac-popover-info.module';
import { AnacRaitingModule } from './_components/anac-raiting/anac-raiting.module';
import { AnacSidebarModule } from './_components/anac-sidebar/anac-sidebar.module';
import { AnacSliderModule } from './_components/anac-slider/anac-slider.module';
import { AnacSpinnerModule } from './_components/anac-spinner/anac-spinner.module';
import { AnacStepperModule } from './_components/anac-stepper/anac-stepper.module';
import { AnacTabModule } from './_components/anac-tab/anac-tab.module';
import { AnacTableModule } from './_components/anac-table/anac-table.module';
import { AnacLibToasterModule } from './_components/anac-toaster/anac-lib-toaster.module';
import { AnacToggleModule } from './_components/anac-toggle/anac-toggle.module';
import { AnacWrapperModule } from './_wrapper/anac-wrapper.module';
import { AnacTornaIndietroModule } from './_components/anac-torna-indietro/anac-torna-indietro.module';
import { AnacEmptyModule } from './_components/anac-empty/anac-empty.module';

@NgModule({
  declarations: [
  ],
  imports: [
    CommonModule,
    FormsModule,
    AnacLibToasterModule,
    AnacLibModalModule,
    AnacCookieModule,
    AnacSpinnerModule,
    AnacPaginationModule,
    AnacTableModule,
    AnacCardModule,
    AnacButtonModule,
    AnacWrapperModule,
    AnacCarouselModule,
    AnacDropdownModule,
    AnacStepperModule,
    AnacTabModule,
    AnacAvatarModule,
    AnacChipModule,
    AnacPopoverInfoModule,
    NgbModule,
    AnacSliderModule,
    AnacRaitingModule,
    AnacGoUpButtonModule,
    AnacToggleModule,
    AnacBreadcrumbModule,
    AnacSidebarModule,
    AnacHelpModule,
    AnacFiltriDinamiciModule,
    AnacAvvisoInformativoModule,
    AnacPageNotFoundModule,
    AnacTornaIndietroModule,
    AnacEmptyModule,
  ],
  exports: [
    AnacLibToasterModule,
    AnacLibModalModule,
    AnacCookieModule,
    AnacSpinnerModule,
    AnacPaginationModule,
    AnacTableModule,
    AnacCardModule,
    AnacButtonModule,
    AnacWrapperModule,
    AnacCarouselModule,
    AnacDropdownModule,
    AnacStepperModule,
    AnacTabModule,
    AnacAvatarModule,
    AnacChipModule,
    AnacPopoverInfoModule,
    AnacSliderModule,
    AnacRaitingModule,
    AnacGoUpButtonModule,
    AnacToggleModule,
    AnacBreadcrumbModule,
    AnacSidebarModule,
    AnacHelpModule,
    AnacFiltriDinamiciModule,
    AnacAvvisoInformativoModule,
    AnacPageNotFoundModule,
    AnacTornaIndietroModule,
    AnacEmptyModule,
  ],
  providers: [
  ]
})
export class AnacLibUiKitModule { }
