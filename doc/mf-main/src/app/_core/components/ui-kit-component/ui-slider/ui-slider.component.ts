import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-slider',
  templateUrl: './ui-slider.component.html',
  styleUrls: ['./ui-slider.component.scss'],
})
export class UiSliderComponent implements OnInit {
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

  // ui-slider.component.ts
  handleSlide(event: any){
  }

  `;
  codeHTML = `
  <!-- UI-SLIDER  ui-slider.component.html -->
  <div class="d-flex align-items-center ms-2 me-2">
        <lib-anac-slider [label]="'Esempio slider da 1 a 5'" (selectedRating)="handleSlide($event)"></lib-anac-slider>
    </div>
    <!-- UI-SLIDER -->`;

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

  handleSlide(event: any) {
    this.logger.info('Slider: ' + event);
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
