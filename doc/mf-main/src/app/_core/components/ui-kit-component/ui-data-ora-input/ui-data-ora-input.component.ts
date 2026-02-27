import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-data-ora-input',
  templateUrl: './ui-data-ora-input.component.html',
  styleUrls: ['./ui-data-ora-input.component.scss']
})
export class UiDataOraInputComponent implements OnInit{

  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) { }

  codeTS = ` `;
  codePage = '';

  codeHTML = `
  <div class="form-group col-md-6">
  <label class="active" for="exampleInputTime">{{
      "ui-module.Form3" | translate
      }}</label>
  <input type="time" class="form-control" id="exampleInputTime" min="9:00" max="18:00" />
  </div>
  <div class="form-group col-md-6">
  <label class="active" for="dateStandard">{{
      "ui-module.Form4" | translate
      }}</label>
  <input type="date" id="dateStandard" name="dateStandard" />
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
