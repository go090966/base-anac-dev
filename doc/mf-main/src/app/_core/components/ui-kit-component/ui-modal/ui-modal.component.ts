import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  ButtonSize,
  ModalAnacService,
  ThemeColor,
  THEME_COLORS_ENUM,
  AnacLibToastService,
  UI_LABELS_ANAC
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-modal',
  templateUrl: './ui-modal.component.html',
  styleUrls: ['./ui-modal.component.scss'],
})
export class UiModalComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  type?: 'success' | 'warning' | 'info' | 'danger' = 'info';


  codeTS = `
  // ui-modal.component.ts

  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  constructor(
    private genericModalService: ModalAnacService
  ) { }


  openModal() {
    this.genericModalService.openModalErrore('Questa è una modale generica che ti porta alla home');
  }

  openModalCustom() {
    const funzioneConferma = async (): Promise<void> => {
      this.logMessage('funzione custom');
    };
    const customBtn = [];
    const btn = {
      label: UI_LABELS_ANAC.CHIUDI,
      route: null,
      style: THEME_COLORS_ENUM.PRIMARY_OUTLINE,
      functionBtn: null
    };
    const btn2 = {
      label: UI_LABELS_ANAC.CONFERMA,
      route: null,
      style: THEME_COLORS_ENUM.PRIMARY,
      functionBtn: funzioneConferma
    };
    customBtn.push(btn);
    customBtn.push(btn2);
    this.genericModalService.openModalGenerico('Generic Modal', 'Sei sicuro di voler chiudere la pagina?', customBtn);
  }

  `;
  codeHTML = `
  <!-- UI-MODAL  componente (ngb-modal) generato dinamicamente attraverso Service -->
  <div class="ms-2 me-2">
    <lib-anac-button (click)="openModal()"[size]="buttonSize.md" [color]="themeColor.primary">
        Apri Modale
    </lib-anac-button>
    Questo esempio apre una modale generica di errore che riporta alla home
  </div>
  <div class="ms-2 me-2 mt-2">
    <lib-anac-button (click)="openModalCustom()" [size]="buttonSize.md" [color]="themeColor.primary">
        Apri Modale
    </lib-anac-button>
    Questo esempio apre una modale custom, con annulla per chiudere la modale e conferma per lanciare una funzione di log
  </div>
  <!-- UI-MODAL -->
  `;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  constructor(
    private genericModalService: ModalAnacService,
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) { }

  ngOnInit(): void {
    this.initCode();
  }


  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  openModal() {
    const lang = this.localizationService?.getLang() as any;
    this.genericModalService.openModalErrore(
      this.localizationService.translate('ui-module.ModalDescr1'),
      undefined,
      undefined,
      lang
    );
  }

  openModalType() {
    const funzioneConferma = async (): Promise<void> => {
    };
    const customBtn = [];
    const btn = {
      label: this.localizationService.translate(UI_LABELS_ANAC.ANNULLA),
      route: null,
      style: THEME_COLORS_ENUM.PRIMARY_OUTLINE,
      functionBtn: null,
    };
    const btn2 = {
      label: this.localizationService.translate(UI_LABELS_ANAC.CONFERMA),
      route: null,
      style: THEME_COLORS_ENUM.PRIMARY,
      functionBtn: funzioneConferma,
    };
    customBtn.push(btn);
    customBtn.push(btn2);

    const lang = this.localizationService?.getLang() as any;
    switch (this.type) {
      case 'danger':
        this.genericModalService.openModalErrore(
          this.localizationService.translate('ui-module.ModalDescr2'),
          customBtn,
          undefined,
          lang
        );
        break;
      case 'info':
        this.genericModalService.openModalInfo(
          this.localizationService.translate('ui-module.ModalDescr2'),
          customBtn,
          undefined,
          lang
        );
        break;
      case 'success':
        this.genericModalService.openModalSuccess(
          this.localizationService.translate('ui-module.ModalDescr2'),
          customBtn,
          undefined,
          lang,
          'Ok Modal',
        );
        break;
      case 'warning':
        this.genericModalService.openModalWarning(
          this.localizationService.translate('ui-module.ModalDescr2'),
          customBtn,
          undefined,
          lang
        );
        break;

      default:
        this.genericModalService.openModalInfo(
          this.localizationService.translate('ui-module.ModalDescr2'),
          customBtn,
          undefined,
          lang
        );
        break;
    }

  }

  openModalCustom() {
    const funzioneConferma = async (): Promise<void> => {
    };
    const customBtn = [];
    const btn = {
      label: this.localizationService.translate(UI_LABELS_ANAC.ANNULLA),
      route: null,
      style: THEME_COLORS_ENUM.PRIMARY_OUTLINE,
      functionBtn: null,
    };
    const btn2 = {
      label: this.localizationService.translate(UI_LABELS_ANAC.CONFERMA),
      route: null,
      style: THEME_COLORS_ENUM.PRIMARY,
      functionBtn: funzioneConferma,
    };
    customBtn.push(btn);
    customBtn.push(btn2);
    this.genericModalService.openModalGenerico(
      'Generic Modal',
      this.localizationService.translate('ui-module.ModalDescr2'),
      customBtn
    );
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
