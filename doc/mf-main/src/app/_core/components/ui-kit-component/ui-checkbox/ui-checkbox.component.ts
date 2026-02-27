import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-checkbox',
  templateUrl: './ui-checkbox.component.html',
  styleUrls: ['./ui-checkbox.component.scss']
})
export class UiCheckboxComponent implements OnInit {
  codePage = '';

  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) { }


  codeTS = ` `;

  codeHTML = `
    <div class="col-md-6">
        <div class="form-check">
          <input id="checkbox2" type="checkbox" />
          <label for="checkbox2">{{ "ui-module.Form8" | translate }}</label>
        </div>
    </div>
  `;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }

  ngOnInit() {
    this.initCode();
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
