import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { Component } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-radio-input',
  templateUrl: './ui-radio-input.component.html',
  styleUrls: ['./ui-radio-input.component.scss']
})
export class UiRadioInputComponent {

  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) {
    this.initCode();
  }

  codePage = '';

  codeTS = ` `;

  codeHTML = `
  <div class="form-check">
  <input name="gruppo1" type="radio" id="radio1" checked />
  <label for="radio1">{{ "ui-module.Form5" | translate }}</label>
  </div>
  <div class="form-check">
  <input name="gruppo1" type="radio" id="radio2" />
  <label for="radio2">{{ "ui-module.Form6" | translate }}</label>
  </div>
  <div class="form-check">
  <input name="gruppo1" type="radio" id="radio3" disabled />
  <label for="radio3">{{ "ui-module.Form10" | translate }}</label>
  </div>
  `;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }



  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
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
