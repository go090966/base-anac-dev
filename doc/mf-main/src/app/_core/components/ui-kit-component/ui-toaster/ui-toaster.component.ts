import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacLibToastService,
  ButtonSize,
  ThemeColor
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-toaster',
  templateUrl: './ui-toaster.component.html',
  styleUrls: ['./ui-toaster.component.scss'],
})
export class UiToasterComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  codeTS = `
// Inserire il componente dinamico <anac-lib-toasts></anac-lib-toasts> nella root dell'applicativo
// utilizzare il service AnacLibToastService per richiamare il toast.
  constructor(
    private toasterService: AnacLibToastService,
  ) { }


  okToast() {
    this.toasterService.okToast('Toast esempio success');
  }

  alertToast() {
    this.toasterService.alertToast('Toast esempio danger');
  }

  warningToast() {
    this.toasterService.warningToast('Toast esempio warning');
  }
  `;

  codeHTML = `
  <!-- UI-TOASTER -->
  <anac-lib-toasts></anac-lib-toasts>
  <!-- UI-TOASTER -->`;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;
  codePage = '';

  constructor(
    private toasterService: AnacLibToastService,
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
  ) { }

  ngOnInit(): void {
    this.initCode();
  }


  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  okToast() {
    this.toasterService.okToast(
      this.localizationService.translate('ui-module.Toast1')
    );
  }

  alertToast() {
    this.toasterService.alertToast(
      this.localizationService.translate('ui-module.Toast2')
    );
  }

  warningToast() {
    this.toasterService.warningToast(
      this.localizationService.translate('ui-module.Toast3')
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
