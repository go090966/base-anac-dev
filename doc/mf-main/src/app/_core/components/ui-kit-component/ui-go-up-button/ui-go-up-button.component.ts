import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-go-up-button',
  templateUrl: './ui-go-up-button.component.html',
  styleUrls: ['./ui-go-up-button.component.scss'],
})
export class UiGoUpButtonComponent implements OnInit {
  constructor(
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
    private localizationService: LocalizationService,
  ) { }

  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  show = false;
  codePage = '';

  codeTS = `
  // inserire il componente  <lib-go-up-button></lib-go-up-button> nella root dell'applicazione
  `;
  codeHTML = `
  <!--GO-UP -->
  <lib-go-up-button></lib-go-up-button>
  `;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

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

  apri() {
    this.show = true;
  }
  chiudi() {
    this.show = false;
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
