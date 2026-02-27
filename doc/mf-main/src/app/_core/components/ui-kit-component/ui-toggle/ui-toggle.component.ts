import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-toggle',
  templateUrl: './ui-toggle.component.html',
  styleUrls: ['./ui-toggle.component.scss'],
})
export class UiToggleComponent implements OnInit {
  constructor(
    private logger: NGXLogger,
    private activateRoute: ActivatedRoute,
    private localizationService: LocalizationService,
    private toasterService: AnacLibToastService,
  ) { }

  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';

  codeTS = `
  // ui-toggle.component.ts
  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  `;
  codeHTML = `
  <!-- UI-TOGGLE -->
  <lib-anac-toggle (emittedValue)="getValue($event)" [label]="'Esempio di toggle'"></lib-anac-toggle>
  <!-- UI-TOGGLE -->`;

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

  getValue(event: any) {
    this.logger.info('toggle: ' +  event);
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
