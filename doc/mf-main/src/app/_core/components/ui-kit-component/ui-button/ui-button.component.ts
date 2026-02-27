import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-button',
  templateUrl: './ui-button.component.html',
  styleUrls: ['./ui-button.component.scss'],
})
export class UiButtonComponent implements OnInit {
  constructor(
    private logger: NGXLogger,
    private activateRoute: ActivatedRoute,
    private localizationService: LocalizationService,
    private toasterService: AnacLibToastService,
  ) { }

  pathHome = CONSTANTS.PATH_HOME;
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  codeTS = `
    // ui-button.component.ts
    pathHome = CONSTANTS.PATH_HOME;
    themeColor = ThemeColor;
    buttonSize = ButtonSize;


  `;
  codeHTML = `
    <!-- UI-BUTTON  ui-button.component.html -->

    <div class="row txtColor mx-5 d-flex justify-content-center txtColor">

        <div class="col mt-2 mx-2">
            <lib-anac-button [size]="buttonSize.md" [color]="themeColor.primary" (click)="consoleLog('btn-1')">
                PRIMARY
            </lib-anac-button>
        </div>
        <div class="col mt-2 mx-2">
            <lib-anac-button [size]="buttonSize.md" [color]="themeColor.primary" [outline]="true" [disabled]="false"  (click)="consoleLog('btn-1')">
                OUTLINE
            </lib-anac-button>
        </div>
        <div class="col mt-2 mx-2">
            <lib-anac-button [size]="buttonSize.md" [color]="themeColor.primary" [outline]="false" [disabled]="true"  (click)="consoleLog('btn-1-out')">
                DISABLED
            </lib-anac-button>
        </div>
        <div class="col mt-2 mx-2">
            <lib-anac-button [size]="buttonSize.md" [color]="themeColor.secondary"  (click)="consoleLog('btn-2')">
                SECONDARY
            </lib-anac-button>
        </div>
        <div class="col mt-2 mx-2">
            <lib-anac-button [size]="buttonSize.md" [color]="themeColor.success"  (click)="consoleLog('btn-3')">
                SUCCESS
            </lib-anac-button>
        </div>
        <div class="col mt-2 mx-2">
            <lib-anac-button [size]="buttonSize.md" [color]="themeColor.warning"  (click)="consoleLog('btn-4')">
                WARNING
            </lib-anac-button>
        </div>
        <div class="col mt-2 mx-2">
            <lib-anac-button [size]="buttonSize.md" [color]="themeColor.danger"  (click)="consoleLog('btn-5')">
                DANGER
            </lib-anac-button>
        </div>

</div>

<div class=" mt-5 d-flex justify-content-center">
  <div class=" mt-2 mx-2">
      <lib-anac-button [size]="buttonSize.md" [trasparentArrow]="'left'"  (click)="consoleLog('btn-7')">
          ARROW
      </lib-anac-button>
  </div>
  <div class=" mt-2 mx-2">
      <lib-anac-button [size]="buttonSize.md" [trasparentArrow]="'right'"  (click)="consoleLog('btn-6')">
          ARROW
      </lib-anac-button>
  </div>
</div>

<div class="row mt-5 d-flex justify-content-center">

  <div class="col-12 mt-2 mx-2">
      <lib-anac-spid-button [route]="'/'+pathHome" (spidClick)="getValue($event)" [testo]="testoSPID"></lib-anac-spid-button>
  </div>
  <div class="col-12 mt-2 mx-2">
      <lib-anac-cns-button [route]="'/'+pathHome" (cnsClick)="getValue($event)" [testo]="testoCNS"></lib-anac-cns-button>
  </div>
  <div class="col-12 mt-2 mx-2">
      <lib-anac-cie-button (cieClick)="getValue($event)" [testo]="testoCIE"></lib-anac-cie-button>
  </div>

</div>

<div class="mt-5 d-flex justify-content-center">

  <div class="mt-2 mx-2">
      <lib-anac-button [size]="buttonSize.md" [color]="themeColor.primary" [routerLink]="['/'+pathHome]"  (click)="consoleLog('routing')">
          Home
      </lib-anac-button>
  </div>

</div>
<!-- UI-BUTTON-->`;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;
  testoSPID = this.localizationService.translate('Accedi con SPID');
  testoCNS = this.localizationService.translate('Accedi con CNS');
  testoCIE = this.localizationService.translate('Accedi con CIE');
  ngOnInit(): void {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  consoleLog(message: string) {
    this.logger.info(message);
  }

  getValue(event: any) {
    this.logger.info(event);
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
