import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { AfterViewInit, Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';
declare var bootstrap: any;

@Component({
  selector: 'ui-kit-app-ui-progress-indicator',
  templateUrl: './ui-progress-indicator.component.html',
  styleUrls: ['./ui-progress-indicator.component.scss']
})
export class UiProgressIndicatorComponent implements OnInit, AfterViewInit {

  codePage = '';
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  codeTS = `
  declare const bootstrap: any;
  rating = 0.25;
  ngAfterViewInit(): void {
    this.inizializzaProgress();
  }
  inizializzaProgress(): void {
    const progElement = document.getElementById('prog-donut-1');
    const progDonut = new bootstrap.ProgressDonut(progElement, {
      value: this.rating,
    });
  }
  `;
  codeHTML = `
  <div class="row d-flex justify-content-center txtColor" >
    <div class="col-12 col-sm-6" style="text-align: -webkit-center" [hidden]="isHidden()">
        <p><strong>Progress Indicator</strong></p>
        <div class="progress-donut-wrapper">
            <div class="progress-donut" id="prog-donut-1" data-bs-progress-donut></div>
            <span class="visually-hidden"></span>
        </div>
    </div>
  </div>
`;
  rating = 0.25;

  constructor(
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
    private localizationService: LocalizationService,
  ) {

  }
  ngAfterViewInit(): void {
    this.inizializzaProgress();
  }

  ngOnInit(): void {
    this.initCode();
  }

  inizializzaProgress(): void {
    const progElement = document.getElementById('prog-donut-1');
    if (bootstrap) {
      const progDonut = new bootstrap.ProgressDonut(progElement, {
        value: this.rating,
      });
    }
  }


  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }

  isHidden() {
    return this.currentMode !== 'descrizione';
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
