import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
    selector: 'anac-ui-kit-ui-collout',
    templateUrl: './ui-collout.component.html',
    styleUrls: ['./ui-collout.component.scss'],
})
export class UiColloutComponent implements OnInit {
    constructor(
        private logger: NGXLogger,
        private activateRoute: ActivatedRoute,
        private toasterService: AnacLibToastService,
        private localizationService: LocalizationService,
    ) { }
    themeColor = ThemeColor;
    buttonSize = ButtonSize;
    codePage = '';

    codeTS = `
  // ui-collout.component.ts
  themeColor = ThemeColor;
  buttonSize = ButtonSize;


  `;
    codeHTML = `
  <!-- UI-COLLOUT  ui-collout.component.html -->
  <div class="mt-5">
  <div>
      <lib-anac-collout-wrapper [id]="'collout1'" [title]="'Lorem Ipsum'">
          <div>
              <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
              industry's standard dummy text ever since the 1500s, when an unknown printer took a galley of type and
              scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap
              into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the
              release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing
              software like Aldus PageMaker including versions of Lorem Ipsum.
          </div>
      </lib-anac-collout-wrapper>
  </div>
  <div class="mt-2">
      <lib-anac-collout-wrapper [id]="'collout2'">
          <div>
              <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
              industry's standard dummy text ever since the 1500s, when an unknown printer took a galley of type and
              scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap
              into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the
              release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing
              software like Aldus PageMaker including versions of Lorem Ipsum.
          </div>
      </lib-anac-collout-wrapper>
  </div>
  <div class="mt-2">
      <lib-anac-collout-wrapper [id]="'collout3'" [title]="'Success'" [option]="'success'">
          <div>
              <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
              industry's standard dummy text ever since the 1500s.
          </div>
      </lib-anac-collout-wrapper>
  </div>
  <div class="mt-2">
      <lib-anac-collout-wrapper [id]="'collout3'" [title]="'Warning'" [option]="'warning'">
          <div>
              <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
              industry's standard dummy text ever since the 1500s.
          </div>
      </lib-anac-collout-wrapper>
  </div>
  <div class="mt-2">
      <lib-anac-collout-wrapper [id]="'collout3'" [title]="'Danger'" [option]="'danger'">
          <div>
              <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
              industry's standard dummy text ever since the 1500s.
          </div>
      </lib-anac-collout-wrapper>
  </div>
  <div class="mt-2">
      <lib-anac-collout-wrapper [id]="'collout3'" [title]="'Important'" [option]="'important'">
          <div>
              <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
              industry's standard dummy text ever since the 1500s.
          </div>
      </lib-anac-collout-wrapper>
  </div>
  <div class="mt-2">
      <lib-anac-collout-wrapper [id]="'collout3'" [title]="'Note'" [option]="'note'">
          <div>
              <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
              industry's standard dummy text ever since the 1500s.
          </div>
      </lib-anac-collout-wrapper>
  </div>
</div>
<!-- UI-COLLOUT -->`;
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
