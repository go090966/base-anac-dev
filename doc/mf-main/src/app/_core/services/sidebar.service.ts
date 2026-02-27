import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacOptionSidebar, SidebarField } from '@anacnpm/anac-lib-ui-kit';
import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class SidebarService {

  option = new AnacOptionSidebar();

  constructor(
    private localizationService: LocalizationService
  ) { }

  initSidebar() {
    const path = '/dev/ui-kit';

    const homeLabel = 'UI-Kit';
    const menuLabel = 'menu di navigazione';
    const componentiLabel = 'componenti';
    const formLabel = 'form';
    const utilitiesLabel = 'utilities';


    const fieldHome = new SidebarField();
    fieldHome.label = homeLabel;
    fieldHome.routerLink = path;

    const fieldMenu = new SidebarField();
    fieldMenu.label = this.localizationService.translate(menuLabel);
    fieldMenu.fields = new Array();

    const fieldComponenti = new SidebarField();
    fieldComponenti.label = this.localizationService.translate(componentiLabel);
    fieldComponenti.fields = new Array();

    const fieldForm = new SidebarField();
    fieldForm.label = this.localizationService.translate(formLabel);
    fieldForm.fields = new Array();

    const fieldUtilities = new SidebarField();
    fieldUtilities.label = this.localizationService.translate(utilitiesLabel);
    fieldUtilities.fields = new Array();


    this.option.fields = new Array();

    const menuList = [
      { option: 'ui-breadcrumb', name: 'breadcrumb.molliche' },
      { option: 'ui-sidebar', name: 'sidebar' },
      { option: 'ui-go-up-button', name: 'goup' },
      { option: 'ui-torna-indietro', name: 'Torna indietro' }
    ];

    const componentiList = [
      { option: 'ui-tooltip', name: 'tooltip' },
      { option: 'ui-tab', name: 'tab' },
      { option: 'ui-stepper', name: 'stepper' },
      { option: 'ui-popover', name: 'popover' },
      { option: 'ui-pagination', name: 'pagination' },
      { option: 'ui-modal', name: 'modal' },
      { option: 'ui-dropdown', name: 'dropdown' },
      { option: 'ui-cookie', name: 'cookie' },
      { option: 'ui-collapse', name: 'collapse' },
      { option: 'ui-chip', name: 'chip' },
      { option: 'ui-carousel', name: 'carousel' },
      { option: 'ui-collout', name: 'callout' },
      { option: 'ui-card', name: 'card' },
      { option: 'ui-button', name: 'button' },
      { option: 'ui-avatar', name: 'avatar' },
      { option: 'ui-alert', name: 'alert' },
      { option: 'ui-toast', name: 'toast' },
      { option: 'ui-table', name: 'table' },
      { option: 'ui-card-menu', name: 'card menu' },
      { option: 'ui-avviso-informativo', name: 'avviso informativo' },
      { option: 'ui-rating', name: 'rating' },
      { option: 'ui-progress-indicator', name: 'progress indicator' },
      { option: 'ui-accordion', name: 'accordion' }
    ];

    const formList = [
      { option: 'ui-text-input', name: 'text input' },
      { option: 'ui-data-ora-input', name: 'data e ora' },
      { option: 'ui-radio-input', name: 'radio' },
      { option: 'ui-checkbox', name: 'checkbox' },
      { option: 'ui-ng-select', name: 'ng-select' },
      { option: 'ui-form', name: 'form-io' },
      { option: 'ui-slider', name: 'slider' },
      { option: 'ui-toggle', name: 'toggle' },
      { option: 'ui-input-numerico', name: 'input numerico' },
      { option: 'ui-upload', name: 'upload' }
    ];

    const utilitiesList = [
      { option: 'ui-paletta', name: 'paletta' },
      { option: 'ui-filtro-tabella', name: 'filtro Tabella' },
      { option: 'ui-filtro-dinamico', name: 'filtro Dinamico' },
    ];


    menuList.forEach((element) => {
      const fieldArray = new SidebarField();
      fieldArray.label = this.localizationService?.translate(element.name);
      fieldArray.routerLink = path + '/' + element.option;
      fieldMenu.fields.push(fieldArray);
    });

    componentiList.forEach((element) => {
      const fieldArray = new SidebarField();
      fieldArray.label = element.name ? this.localizationService?.translate(element.name) : element.option;
      fieldArray.routerLink = path + '/' + element.option;
      fieldComponenti.fields.push(fieldArray);
    });

    formList.forEach((element) => {
      const fieldArray = new SidebarField();
      fieldArray.label = element.name ? this.localizationService.translate(element.name) : element.option;
      fieldArray.routerLink = path + '/' + element.option;
      fieldForm.fields.push(fieldArray);
    });

    utilitiesList.forEach((element) => {
      const fieldArray = new SidebarField();
      fieldArray.label = element.name ? this.localizationService.translate(element.name) : element.option;
      fieldArray.routerLink = path + '/' + element.option;
      fieldUtilities.fields.push(fieldArray);
    });

    this.option.fields.push(fieldHome);
    this.option.fields.push(this.ordinaLista(fieldMenu));
    this.option.fields.push(this.ordinaLista(fieldComponenti));
    this.option.fields.push(this.ordinaLista(fieldForm));
    this.option.fields.push(this.ordinaLista(fieldUtilities));
  }

  // ordinamento alfabetico in base al campo name
  ordinaLista(sidebarField: SidebarField): SidebarField {
    let fields = sidebarField.fields;
    fields = fields.sort((a: any, b: any) => a.label > b.label ? 1 : -1);
    sidebarField.fields = fields;
    return sidebarField;
  }
}
