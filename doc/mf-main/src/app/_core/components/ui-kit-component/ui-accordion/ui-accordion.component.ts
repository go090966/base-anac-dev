import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-accordion',
  templateUrl: './ui-accordion.component.html',
  styleUrls: ['./ui-accordion.component.scss']
})
export class UiAccordionComponent implements OnInit {

  codePage = '';
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  codeTS = `
  `;

  codeHTML = `
  <!-- UI-ACCORDION  ui-accordion.component.html -->
  <div class="row d-flex justify-content-center txtColor">
  <div class="col-12 px-2" [hidden]="isHidden()">
      <lib-accordion-wrapper [id]="'accordion-esempio'">
          <div class="accordion-item">
              <h2 class="accordion-header " id="heading1c">
                  <button class="accordion-button" type="button" data-bs-toggle="collapse"
                      data-bs-target="#collapse1c" aria-expanded="true" aria-controls="collapse1c" [innerHTML]="'ui-module.AccordionItemTitle1' | translate">
                  </button>
              </h2>
              <div id="collapse1c" class="accordion-collapse collapse show" role="region" aria-labelledby="heading1c">
                  <div class="accordion-body">
                      Vestibulum hendrerit ultrices nibh, sed pharetra lacus ultrices eget. Morbi et ipsum et sapien
                      dapibus facilisis. Integer eget semper nibh. Proin enim nulla, egestas ac rutrum eget,
                      ullamcorper nec turpis.
                  </div>
              </div>
          </div>
          <div class="accordion-item">
              <h2 class="accordion-header " id="heading2c">
                  <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse"
                      data-bs-target="#collapse2c" aria-expanded="false" aria-controls="collapse2c" [innerHTML]="'ui-module.AccordionItemTitle2' | translate">
                  </button>
              </h2>
              <div id="collapse2c" class="accordion-collapse collapse" role="region" aria-labelledby="heading2c">
                  <div class="accordion-body">
                      Vestibulum hendrerit ultrices nibh, sed pharetra lacus ultrices eget. Morbi et ipsum et sapien
                      dapibus facilisis. Integer eget semper nibh. Proin enim nulla, egestas ac rutrum eget,
                      ullamcorper nec turpis.
                  </div>
              </div>
          </div>
          <div class="accordion-item">
              <h2 class="accordion-header " id="heading3c">
                  <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse"
                      data-bs-target="#collapse3c" aria-expanded="false" aria-controls="collapse3c" [innerHTML]="'ui-module.AccordionItemTitle3' | translate">
                  </button>
              </h2>
              <div id="collapse3c" class="accordion-collapse collapse" role="region" aria-labelledby="heading3c">
                  <div class="accordion-body">
                      Vestibulum hendrerit ultrices nibh, sed pharetra lacus ultrices eget. Morbi et ipsum et sapien
                      dapibus facilisis. Integer eget semper nibh. Proin enim nulla, egestas ac rutrum eget,
                      ullamcorper nec turpis.
                  </div>
              </div>
          </div>
      </lib-accordion-wrapper>
  </div>
</div>
  `;

  constructor(
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
    private localizationService: LocalizationService,
  ) { }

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
