import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacLibToastService,
  AnacOptionSidebar,
  ButtonSize,
  SidebarField,
  ThemeColor
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-sidebar',
  templateUrl: './ui-sidebar.component.html',
  styleUrls: ['./ui-sidebar.component.scss'],
})
export class UiSidebarComponent implements OnInit {

  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';

  codeTS = `
  // ui-sidebar.component.ts

  option = new AnacOptionSidebar();

  ngOnInit(): void {

    const path = '/' + CONSTANTS.PATH_HOME + '/ui-kit';

    this.option.fields = new Array();
    const field1 = new SidebarField();
    field1.label = 'Gruppo';
    field1.fields = new Array();

    const subField1 = new SidebarField();
    subField1.label = 'Pagina 1';
    subField1.routerLink =  path + '/pagina1';

    const subField2 = new SidebarField();
    subField2.label = 'Pagina 2';
    subField2.routerLink = path + '/pagina2';

    field1.fields.push(subField1);
    field1.fields.push(subField2);

    const field2 = new SidebarField();
    field2.label = 'UI-KIT';
    field2.routerLink = path;

    this.option.fields.push(field1);
    this.option.fields.push(field2);
  }

  `;
  codeHTML = `
  <!-- UI-SIDEBAR  ui-sidebar.component.html -->
  <lib-anac-sidebar [id]="'sidebar_menu'" [titolo]="'Menù'" [option]="option"></lib-anac-sidebar>
  <!-- UI-SIDEBAR -->
  `;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  option = new AnacOptionSidebar();

  constructor(
    private activateRoute: ActivatedRoute,
    private localizationService: LocalizationService,
    private toasterService: AnacLibToastService,
  ) {

  }

  ngOnInit(): void {
    const path = '/' + CONSTANTS.PATH_HOME + '/ui-kit';
    this.initCode();

    this.option.fields = new Array();

    const field0 = new SidebarField();
    field0.label = 'Router 0';
    field0.routerLink = path + '/pagina0';

    const field1 = new SidebarField();
    field1.label = this.localizationService.translate('gruppo');
    field1.fields = new Array();

    const subField1 = new SidebarField();
    subField1.label = 'Router 1';
    subField1.routerLink = path + '/pagina1';

    const subField2 = new SidebarField();
    subField2.label = 'Router 2';
    subField2.routerLink = path + '/pagina2';

    field1.fields.push(subField1);
    field1.fields.push(subField2);

    const field2 = new SidebarField();
    field2.label = 'UI-KIT';
    field2.routerLink = path;

    this.option.fields.push(field0);
    this.option.fields.push(field1);
    this.option.fields.push(field2);
  }


  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }


  copyToClipboard(text: string) {
    try {

      const textarea = document.createElement('textarea');
      textarea.value = text;
      textarea.setAttribute('readonly', '');
      textarea.style.position = 'absolute';
      textarea.style.left = '-9999px';
      document.body.appendChild(textarea);
      textarea.select();
      document.execCommand('copy');
      document.body.removeChild(textarea);
      this.toasterService.okToast(this.localizationService.translate('copiaSuccesso')
      );
    } catch (error) {
      this.toasterService.alertToast(this.localizationService.translate('copiaErrore'));

    }
  }

}
