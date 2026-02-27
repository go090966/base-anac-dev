import { LocalizationService } from '@anacnpm/anac-lib-language';
import { assetUrl } from 'src/single-spa/asset-url';

import {
  ActionOptions,
  AnacLibToastService,
  ButtonSize,
  DropdownOptions,
  ThemeColor,
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-dropdown',
  templateUrl: './ui-dropdown.component.html',
  styleUrls: ['./ui-dropdown.component.scss'],
})
export class UiDropdownComponent implements OnInit {
  pathHome = CONSTANTS.PATH_HOME;
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';

  codeTS = `
  // ui-dropdown.component.ts
  pathHome = CONSTANTS.PATH_HOME;
  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;
  dpOptions = new DropdownOptions();
  dpOptions2 = new DropdownOptions();
  dpOptions3 = new DropdownOptions();

  constructor() {
    this.inizializzazioneOption();
  }

  inizializzazioneOption() {
    const funzioneConferma = async (): Promise<void> => {
      this.funzioneLog();
    };
    const action1 = new ActionOptions();
    action1.label = 'Titolo';
    action1.header = true;
    const action2 = new ActionOptions();
    action2.label = 'Azione disattivata';
    action2.disabled = true;
    const action3 = new ActionOptions();
    action3.label = 'Azione attivata';
    action3.active = true;
    const action4 = new ActionOptions();
    action4.label = 'Azione grande';
    action4.large = true;
    const action5 = new ActionOptions();
    action5.label = 'divisore';
    action5.divider = true;
    const action6 = new ActionOptions();
    action6.label = 'Azione con icona e funzione';
    action6.icon = assetUrl('img/dropIcon.svg');
    action6.function = funzioneConferma;
    const action7 = new ActionOptions();
    action7.label = 'Azione con routing';
    const actions = new Array<ActionOptions>();
    action7.infoRoute = '/'+this.pathHome;
    actions.push(action1);
    actions.push(action2);
    actions.push(action3);
    actions.push(action4);
    actions.push(action5);
    actions.push(action6);
    actions.push(action7);
    this.dpOptions.azioni = actions;
    this.dpOptions.fw = true;
    this.dpOptions2.azioni = actions;
    this.dpOptions2.button = true;
    this.dpOptions2.color = 'primary';
    this.dpOptions3.dotsMenu = true;
    this.dpOptions3.azioni = actions;
  }
  `;
  codeHTML = `
  <!-- UI-DROPDOWN  ui-dropdown.component.html -->
  <div class="d-flex justify-content-center mt-5">
    <div class="ms-2 me-2 mt-5">
        <lib-anac-dropdown [option]="dpOptions2" [label]="'dropdown bottone'"></lib-anac-dropdown>
    </div>
  </div>

  <div class="d-flex justify-content-center mt-5">
    <div class="ms-2 me-2 mt-5">
        <lib-anac-dropdown [option]="dpOptions3"></lib-anac-dropdown>
    </div>
  </div>

  <div class="d-flex justify-content-center mt-5">
    <div class="ms-2 me-2 mt-5">
      <lib-anac-dropdown [label]="'Apri'|translate">
          <ul class="link-list">
              <li (click)="funzioneLog()"><a class="list-item" [innerHTML]="'Azione'|translate"></a></li>
              <li [routerLink]="['/'+pathHome]"><a class="list-item" [innerHTML]="'Azione'|translate"></a></li>
          </ul>
      </lib-anac-dropdown>
    </div>
  </div>
<!-- UI-DROPDOWN -->`;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;
  dpOptions = new DropdownOptions();
  dpOptions2 = new DropdownOptions();
  dpOptions3 = new DropdownOptions();

  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) {
    this.inizializzazioneOption();
  }

  ngOnInit(): void {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }


  inizializzazioneOption() {
    const funzioneConferma = async (): Promise<void> => {
    };
    const action1 = new ActionOptions();
    action1.label = this.localizationService.translate('ui-module.DropdownOp1');
    action1.header = true;
    const action2 = new ActionOptions();
    action2.label = this.localizationService.translate('ui-module.DropdownOp2');
    action2.disabled = true;
    const action3 = new ActionOptions();
    action3.label = this.localizationService.translate('ui-module.DropdownOp3');
    action3.active = true;
    const action4 = new ActionOptions();
    action4.label = this.localizationService.translate('ui-module.DropdownOp4');
    action4.large = true;
    const action5 = new ActionOptions();
    action5.label = 'divisore';
    action5.divider = true;
    const action6 = new ActionOptions();
    action6.label = this.localizationService.translate('ui-module.DropdownOp5');
    action6.icon = assetUrl('img/dropIcon.svg');
    action6.function = funzioneConferma;
    const action7 = new ActionOptions();
    action7.label = this.localizationService.translate('ui-module.DropdownOp6');
    const actions = new Array<ActionOptions>();
    action7.infoRoute = '/' + this.pathHome;
    actions.push(action1);
    actions.push(action2);
    actions.push(action3);
    actions.push(action4);
    actions.push(action5);
    actions.push(action6);
    actions.push(action7);
    this.dpOptions.azioni = actions;
    this.dpOptions.fw = true;
    this.dpOptions2.azioni = actions;
    this.dpOptions2.button = true;
    this.dpOptions2.color = 'primary';
    this.dpOptions3.dotsMenu = true;
    this.dpOptions3.azioni = actions;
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
