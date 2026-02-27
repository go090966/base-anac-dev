import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-alert',
  templateUrl: './ui-alert.component.html',
  styleUrls: ['./ui-alert.component.scss'],
})
export class UiAlertComponent implements OnInit{
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';

  codeTS = `
  // ui-alert.component.ts
  `;
  codeHTML = `
  <!-- UI-ALERT  ui-alert.component.html -->
  <div>
    <div class="mt-1 col-12">
      <lib-anac-alert-wrapper [type]="'success'">
          Questo è un esempio di alert <strong>Success</strong>.
      </lib-anac-alert-wrapper>
    </div>
    <div class="mt-1 col-12">
      <lib-anac-alert-wrapper [type]="'warning'">
          Questo è un esempio di alert <strong>Warning</strong>.
      </lib-anac-alert-wrapper>
    </div>
    <div class="mt-1 col-12">
      <lib-anac-alert-wrapper [type]="'info'" [title]="'Alert info'">
          Questo è un esempio di alert <strong>Info</strong>.
      </lib-anac-alert-wrapper>
    </div>
    <div class="mt-1 col-12">
      <lib-anac-alert-wrapper [type]="'danger'" [closable]="true" [size]="'lg'">
          Questo è un esempio di alert <strong>Danger</strong>.
      </lib-anac-alert-wrapper>
    </div>
  </div>
  <!-- UI-ALERT -->
  `;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }

  constructor(
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
    private localizationService: LocalizationService,
    ) {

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
