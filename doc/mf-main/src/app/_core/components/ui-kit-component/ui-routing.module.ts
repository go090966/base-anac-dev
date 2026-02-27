import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { UiAlertComponent } from './ui-alert/ui-alert.component';
import { UiAvatarComponent } from './ui-avatar/ui-avatar.component';
import { UiAvvisoInformativoComponent } from './ui-avviso-informativo/ui-avviso-informativo.component';
import { UiButtonComponent } from './ui-button/ui-button.component';
import { UiCardMenuComponent } from './ui-card-menu/ui-card-menu.component';
import { UiCardComponent } from './ui-card/ui-card.component';
import { UiCarouselComponent } from './ui-carousel/ui-carousel.component';
import { UiCheckboxComponent } from './ui-checkbox/ui-checkbox.component';
import { UiChipComponent } from './ui-chip/ui-chip.component';
import { UiCollapseComponent } from './ui-collapse/ui-collapse.component';
import { UiColloutComponent } from './ui-collout/ui-collout.component';
import { UiCookieComponent } from './ui-cookie/ui-cookie.component';
import { UiDataOraInputComponent } from './ui-data-ora-input/ui-data-ora-input.component';
import { UiDropdownComponent } from './ui-dropdown/ui-dropdown.component';
import { UiEsempioFormComponent } from './ui-esempio-form/ui-esempio-form.component';
import { UiEsempioTabellaComponent } from './ui-esempio-tabella/ui-esempio-tabella.component';
import { UiFiltroDinamicoComponent } from './ui-filtro-dinamico/ui-filtro-dinamico.component';
import { UiFiltroTabellaComponent } from './ui-filtro-tabella/ui-filtro-tabella.component';
import { UiFormComponent } from './ui-form/ui-form.component';
import { UiGoUpButtonComponent } from './ui-go-up-button/ui-go-up-button.component';
import { UiHomeComponent } from './ui-home/ui-home.component';
import { UiModalComponent } from './ui-modal/ui-modal.component';
import { UiNgSelectComponent } from './ui-ng-select/ui-ng-select.component';
import { UiPaginationComponent } from './ui-pagination/ui-pagination.component';
import { UiPalettaComponent } from './ui-paletta/ui-paletta.component';
import { UiPopoverInfoComponent } from './ui-popover-info/ui-popover-info.component';
import { UiPopoverComponent } from './ui-popover/ui-popover.component';
import { UiProvaRouteComponent } from './ui-prova-route/ui-prova-route.component';
import { UiRadioInputComponent } from './ui-radio-input/ui-radio-input.component';
import { UiRaitingComponent } from './ui-raiting/ui-raiting.component';
import { UiRouterOutletComponent } from './ui-router-outlet/ui-router-outlet.component';
import { UiSidebarComponent } from './ui-sidebar/ui-sidebar.component';
import { UiSliderComponent } from './ui-slider/ui-slider.component';
import { UiSpinnerComponent } from './ui-spinner/ui-spinner.component';
import { UiStepperComponent } from './ui-stepper/ui-stepper.component';
import { UiTabComponent } from './ui-tab/ui-tab.component';
import { UiTableComponent } from './ui-table/ui-table.component';
import { UiTextInputComponent } from './ui-text-input/ui-text-input.component';
import { UiToasterComponent } from './ui-toaster/ui-toaster.component';
import { UiToggleComponent } from './ui-toggle/ui-toggle.component';
import { UiTooltipComponent } from './ui-tooltip/ui-tooltip.component';
import { UiTornaIndietroComponent } from './ui-torna-indietro/ui-torna-indietro.component';
import { UiInputNumericoComponent } from './ui-input-numerico/ui-input-numerico.component';
import { UiUploadComponent } from './ui-upload/ui-upload.component';
import { UiProgressIndicatorComponent } from './ui-progress-indicator/ui-progress-indicator.component';
import { UiAccordionComponent } from './ui-accordion/ui-accordion.component';

const routes: Routes = [
  {
    path: '',
    component: UiRouterOutletComponent,
    children: [
      { path: '', component: UiHomeComponent, data: { breadcrumb: 'UI-Kit Lib', code: '002' } },
      { path: 'ui-alert', component: UiAlertComponent, data: { breadcrumb: 'Alert', code: '003' } },
      { path: 'ui-breadcrumb', component: UiProvaRouteComponent, data: { breadcrumb: 'breadcrumb.molliche', code: '004' } },
      { path: 'ui-avatar', component: UiAvatarComponent, data: { breadcrumb: 'Avatar', code: '005' } },
      { path: 'ui-button', component: UiButtonComponent, data: { breadcrumb: 'Button', code: '006' } },
      { path: 'ui-card', component: UiCardComponent, data: { breadcrumb: 'Card', code: '007' } },
      { path: 'ui-card-menu', component: UiCardMenuComponent, data: { breadcrumb: 'Card menu', code: '008' } },
      { path: 'ui-carousel', component: UiCarouselComponent, data: { breadcrumb: 'Carousel', code: '009' } },
      { path: 'ui-checkbox', component: UiCheckboxComponent, data: { breadcrumb: 'Checkbox', code: '010' } },
      { path: 'ui-chip', component: UiChipComponent, data: { breadcrumb: 'Chip', code: '011' } },
      { path: 'ui-collapse', component: UiCollapseComponent, data: { breadcrumb: 'Collapse', code: '012' } },
      { path: 'ui-collout', component: UiColloutComponent, data: { breadcrumb: 'Collout', code: '013' } },
      { path: 'ui-cookie', component: UiCookieComponent, data: { breadcrumb: 'Cookie', code: '014' } },
      { path: 'ui-data-ora-input', component: UiDataOraInputComponent, data: { breadcrumb: 'Data-ora-input', code: '015' } },
      { path: 'ui-dropdown', component: UiDropdownComponent, data: { breadcrumb: 'Dropdown', code: '016' } },
      { path: 'ui-esempio-form', component: UiEsempioFormComponent, data: { breadcrumb: 'breadcrumb.kit-esempio-form', code: '017' } },
      {
        path: 'ui-esempio-tabella', component: UiEsempioTabellaComponent,
        data: { breadcrumb: 'breadcrumb.kit-esempio-tabella', code: '018' }
      },
      {
        path: 'ui-filtro-dinamico', component: UiFiltroDinamicoComponent,
        data: { breadcrumb: 'breadcrumb.kit-filtro-dinamico', code: '019' }
      },
      {
        path: 'ui-filtro-tabella', component: UiFiltroTabellaComponent,
        data: { breadcrumb: 'breadcrumb.kit-filtro-tabella', code: '020' }
      },
      { path: 'ui-form', component: UiFormComponent, data: { breadcrumb: 'Form', code: '021' } },
      { path: 'ui-go-up-button', component: UiGoUpButtonComponent, data: { breadcrumb: 'Go up', code: '022' } },
      { path: 'ui-modal', component: UiModalComponent, data: { breadcrumb: 'Modal', code: '023' } },
      { path: 'ui-ng-select', component: UiNgSelectComponent, data: { breadcrumb: 'Ng-select', code: '024' } },
      { path: 'ui-pagination', component: UiPaginationComponent, data: { breadcrumb: 'breadcrumb.kit-paginazione', code: '025' } },
      { path: 'ui-paletta', component: UiPalettaComponent, data: { breadcrumb: 'breadcrumb.kit-paletta', code: '026' } },
      { path: 'ui-popover', component: UiPopoverComponent, data: { breadcrumb: 'Popover', code: '027' } },
      { path: 'ui-popover-info', component: UiPopoverInfoComponent, data: { breadcrumb: 'Popover info', code: '028' } },
      { path: 'ui-prova-route', component: UiProvaRouteComponent, data: { breadcrumb: 'Route', code: '029' } },
      { path: 'ui-radio-input', component: UiRadioInputComponent, data: { breadcrumb: 'Radio input', code: '030' } },
      { path: 'ui-rating', component: UiRaitingComponent, data: { breadcrumb: 'Rating', code: '031' } },
      { path: 'ui-sidebar', component: UiSidebarComponent, data: { breadcrumb: 'Sidebar', code: '032' } },
      { path: 'ui-slider', component: UiSliderComponent, data: { breadcrumb: 'Slider', code: '033' } },
      { path: 'ui-spinner', component: UiSpinnerComponent, data: { breadcrumb: 'Spinner', code: '034' } },
      { path: 'ui-stepper', component: UiStepperComponent, data: { breadcrumb: 'Stepper', code: '035' } },
      { path: 'ui-tab', component: UiTabComponent, data: { breadcrumb: 'Tab', code: '036' } },
      { path: 'ui-table', component: UiTableComponent, data: { breadcrumb: 'Table', code: '037' } },
      { path: 'ui-text-input', component: UiTextInputComponent, data: { breadcrumb: 'Text input', code: '038' } },
      { path: 'ui-toaster', component: UiToasterComponent, data: { breadcrumb: 'Toaster', code: '039' } },
      { path: 'ui-toggle', component: UiToggleComponent, data: { breadcrumb: 'Toggle', code: '040' } },
      { path: 'ui-tooltip', component: UiTooltipComponent, data: { breadcrumb: 'Tooltip', code: '041' } },
      { path: 'ui-toast', component: UiToasterComponent, data: { breadcrumb: 'Toast', code: '042' } },
      {
        path: 'ui-avviso-informativo', component: UiAvvisoInformativoComponent,
        data: { breadcrumb: 'breadcrumb.kit-avviso', code: '043' }
      },
      { path: 'ui-torna-indietro', component: UiTornaIndietroComponent, data: { breadcrumb: 'breadcrumb.kit-back', code: '044' } },
      { path: 'ui-input-numerico', component: UiInputNumericoComponent, data: { breadcrumb: 'Input numerico', code: '046' } },
      { path: 'ui-upload', component: UiUploadComponent, data: { breadcrumb: 'Upload', code: '045' } },
      { path: 'ui-progress-indicator', component: UiProgressIndicatorComponent, data: { breadcrumb: 'Progress indicator', code: '047' }, },
      { path: 'ui-accordion', component: UiAccordionComponent, data: { breadcrumb: 'Accordion', code: '048' }, }
    ],
  },
];

@NgModule({
  declarations: [],
  imports: [RouterModule.forChild(routes)],
})
export class UiRoutingModule { }
