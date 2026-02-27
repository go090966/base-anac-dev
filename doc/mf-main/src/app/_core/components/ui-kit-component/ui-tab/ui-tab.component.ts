import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacLibToastService,
  ButtonSize,
  SingleTabOptions,
  TabOptions,
  ThemeColor
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';
import { assetUrl } from 'src/single-spa/asset-url';

@Component({
  selector: 'anac-ui-kit-ui-tab',
  templateUrl: './ui-tab.component.html',
  styleUrls: ['./ui-tab.component.scss'],
})
export class UiTabComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  codeTS = `
  // ui-tab.component.ts

  themeColor = ThemeColor;
  buttonSize = ButtonSize
  tOptions = new TabOptions();
  tOptions2 = new TabOptions();

  constructor() {
    const tab1 = new SingleTabOptions();
    const tab2 = new SingleTabOptions();
    const tab3 = new SingleTabOptions();
    tab1.label = 'tab1';
    tab2.label = 'tab2';
    tab3.label = 'tab3';
    tab1.id = 'tab1-prova';
    tab2.active = true;
    tab2.id = 'tab2-prova';
    tab2.icon = assetUrl('img/tabIcon.svg');
    tab3.id = 'tab3-prova';
    tab3.active = false;
    const tab12 = new SingleTabOptions();
    const tab22 = new SingleTabOptions();
    const tab32 = new SingleTabOptions();
    tab12.label = 'tab1';
    tab22.label = 'tab2';
    tab32.label = 'tab3';
    tab12.id = 'tab1_2-prova';
    tab12.active = true;
    tab22.id = 'tab2_2-prova';
    tab22.icon = assetUrl('img/tabIcon.svg');
    tab32.id = 'tab3_2-prova';
    tab32.active = false;
    this.tOptions.tabs = new Array<SingleTabOptions>();
    this.tOptions.tabs.push(tab1);
    this.tOptions.tabs.push(tab2);
    this.tOptions.tabs.push(tab3);
    this.tOptions2.tabs = new Array<SingleTabOptions>();
    this.tOptions2.tabs.push(tab12);
    this.tOptions2.tabs.push(tab22);
    this.tOptions2.tabs.push(tab32);
    this.tOptions2.vertical = true;
  }`;

  codeHTML = `
  <!-- UI-TAB  ui-tab.component.html -->
  <div class="row d-flex justify-content-center mb-5">
        <span><strong>Tab con elementi orizzontali</strong></span>
    </div>

  <lib-anac-tab [options]="tOptions">
          <lib-anac-tab-fields [id]="'tab1-prova'">Lorem Ipsum 1</lib-anac-tab-fields>
          <lib-anac-tab-fields [id]="'tab2-prova'" [active]="true">Lorem Ipsum 2</lib-anac-tab-fields>
          <lib-anac-tab-fields [id]="'tab3-prova'">Lorem Ipsum 3</lib-anac-tab-fields>
    </lib-anac-tab>

  <div class="row d-flex justify-content-center mb-5">
          <span><strong>Tab con elementi verticali</strong></span>
      </div>

  <lib-anac-tab [options]="tOptions2">
        <lib-anac-tab-fields [id]="'tab1_2-prova'" [active]="true">Lorem Ipsum 1</lib-anac-tab-fields>
        <lib-anac-tab-fields [id]="'tab2_2-prova'">Lorem Ipsum 2</lib-anac-tab-fields>
        <lib-anac-tab-fields [id]="'tab3_2-prova'">Lorem Ipsum 3</lib-anac-tab-fields>
    </lib-anac-tab>
    <!-- UI-TAB-->`;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  tOptions = new TabOptions();
  tOptions2 = new TabOptions();
  codePage = '';

  constructor(
    private activateRoute: ActivatedRoute,
    private localizationService: LocalizationService,
    private toasterService: AnacLibToastService,
  ) {
    const tab1 = new SingleTabOptions();
    const tab2 = new SingleTabOptions();
    const tab3 = new SingleTabOptions();
    tab1.label = 'tab1';
    tab2.label = 'tab2';
    tab3.label = 'tab3';
    tab1.id = 'tab1-prova';
    tab2.active = true;
    tab2.id = 'tab2-prova';
    tab2.icon = assetUrl('img/tabIcon.svg');
    tab3.id = 'tab3-prova';
    tab3.active = false;
    const tab12 = new SingleTabOptions();
    const tab22 = new SingleTabOptions();
    const tab32 = new SingleTabOptions();
    tab12.label = 'tab1';
    tab22.label = 'tab2';
    tab32.label = 'tab3';
    tab12.id = 'tab1_2-prova';
    tab12.active = true;
    tab22.id = 'tab2_2-prova';
    tab22.icon = assetUrl('img/tabIcon.svg');
    tab32.id = 'tab3_2-prova';
    tab32.active = false;
    this.tOptions.tabs = new Array<SingleTabOptions>();
    this.tOptions.tabs.push(tab1);
    this.tOptions.tabs.push(tab2);
    this.tOptions.tabs.push(tab3);
    this.tOptions2.tabs = new Array<SingleTabOptions>();
    this.tOptions2.tabs.push(tab12);
    this.tOptions2.tabs.push(tab22);
    this.tOptions2.tabs.push(tab32);
    this.tOptions2.vertical = true;
  }

  ngOnInit(): void {
    this.initCode();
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
