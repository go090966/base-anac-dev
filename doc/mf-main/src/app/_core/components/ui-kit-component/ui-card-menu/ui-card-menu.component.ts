import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacCardMenuOptions,
  AnacLibToastService,
  ButtonSize,
  FooterTag,
  ThemeColor,
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from './../../../../_shared/constants';

@Component({
  selector: 'anac-ui-kit-app-ui-card-menu',
  templateUrl: './ui-card-menu.component.html',
  styleUrls: ['./ui-card-menu.component.scss'],
})
export class UiCardMenuComponent implements OnInit {
  pathHome = CONSTANTS.PATH_HOME;
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  codeTS = `export class UiCardMenuComponent implements OnInit {
    pathHome = CONSTANTS.PATH_HOME;
    themeColor = ThemeColor;
    buttonSize = ButtonSize; option = new AnacCardMenuOptions();
    option = new AnacCardMenuOptions();

    constructor(
      private localizationService: LocalizationService,
      private logger: NGXLogger
    ) {
      const optionTag = new FooterTag();
      optionTag.tagName = 'Contratti pubblici';
      optionTag.tagType = 'CP';

      const optionTag1 = new FooterTag();
      optionTag1.tagName = 'Trasparenza';
      optionTag1.tagType = 'TS';

      const optionTag2 = new FooterTag();
      optionTag2.tagName = 'Anticorruzione';
      optionTag2.tagType = 'AC';

      const optionTas = [optionTag, optionTag1, optionTag2] as any;

      this.option.footerTag = optionTas;
      this.option.onlyAuth = false;
      this.option.title = 'Anagrafe Unica delle Stazioni Appaltanti (AUSA)';
      this.option.language = this.localizationService.getLang();
      this.option.readMore = '/' + CONSTANTS.PATH_HOME;
      this.option.serviceLink = '/' + CONSTANTS.PATH_HOME;
    }

    ngOnInit(): void {
      this.logger.info('ui-card-menu');
    }

    selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
      this.currentMode = sezione;
    }
  }`;

  codeHTML = `<div class="row w-100">
  <div class="col-12 col-lg-6 col-xxl-4">
    <lib-anac-card-menu [option]="option">
      <div>Servizio ad accesso libero per i Cittadini e le Imprese</div>
    </lib-anac-card-menu>
  </div>
</div>`;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;
  option = new AnacCardMenuOptions();
  option2 = new AnacCardMenuOptions();

  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) {
    const optionTag = new FooterTag();
    optionTag.tagName = 'Contratti pubblici';
    optionTag.tagType = 'CP';

    const optionTag1 = new FooterTag();
    optionTag1.tagName = 'Trasparenza';
    optionTag1.tagType = 'TS';

    const optionTag2 = new FooterTag();
    optionTag2.tagName = 'Anticorruzione';
    optionTag2.tagType = 'AC';

    const optionTas = [optionTag, optionTag1, optionTag2] as any;

    this.option.footerTag = optionTas;
    this.option.onlyAuth = false;
    this.option.title = this.localizationService.translate('AUSA');
    this.option.language = this.localizationService.getLang();
    this.option.readMore = '/' + CONSTANTS.PATH_HOME;
    this.option.serviceLink = '/' + CONSTANTS.PATH_HOME;

    this.option2.footerTag = optionTas;
    this.option2.onlyAuth = true;
    this.option2.title = this.localizationService.translate('Fascicolo virtuale');
    this.option2.language = this.localizationService.getLang();
    this.option2.readMore = '/' + CONSTANTS.PATH_HOME;
    this.option2.serviceLink = '/' + CONSTANTS.PATH_HOME;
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
