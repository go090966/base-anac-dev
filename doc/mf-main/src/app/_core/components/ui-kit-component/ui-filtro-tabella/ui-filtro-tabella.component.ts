import { LocalizationService } from '@anacnpm/anac-lib-language';
import { ThemeColor, ButtonSize, AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-filtro-tabella',
  templateUrl: './ui-filtro-tabella.component.html',
  styleUrls: ['./ui-filtro-tabella.component.scss']
})
export class UiFiltroTabellaComponent implements OnInit {

  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  cFiscaleFilter = '';
  emailFilter = '';
  codePage = '';
  sessoFilter = '';
  path = '/starter-kit';

  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private router: Router,
    private toasterService: AnacLibToastService,
  ) { }


  codeTS = `
  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  cFiscaleFilter = '';
  emailFilter = '';
  sessoFilter = '';

  clearFilter() {
    this.cFiscaleFilter = '';
    this.emailFilter = '';
    this.sessoFilter = '';
  }
  `;

  codeHTML = `
  <lib-anac-card [title]="'Filtri' | translate" role="region" aria-label="ricerca con filtri">
  <div class="row w-100 mt-5">
    <div class="col-lg-4 col-12">
      <div class="form-group">
        <label for="cFiscale">{{ 'codice fiscale' | translate }}</label>
        <input type="text" class="form-control" id="cFiscale" [(ngModel)]="cFiscaleFilter"
          #cFiscaleModel="ngModel" oninput="this.value = this.value.toUpperCase()">
      </div>
    </div>

    <div class="col-lg-4 col-12">
      <div class="form-group">
        <label for="emailFilter">Email</label>
        <input type="text" class="form-control" id="emailFilter" [(ngModel)]="emailFilter" #email="ngModel">
      </div>
    </div>

    <div class="col-lg-4 col-12">
      <div class="form-group">
        <label for="selectSessoID">{{ 'sesso' | translate }}</label>
        <ng-select id="selectsesso" #MyNgSelect [searchable]="true" [clearable]="true" [(ngModel)]="sessoFilter"
          name="sessoFilter" title="sesso" labelForId="selectSessoID">
          <ng-option [value]="'M'">{{ 'maschio' | translate }}</ng-option>
          <ng-option [value]="'F'">{{ 'femmina' | translate }}</ng-option>
        </ng-select>
      </div>
    </div>

    <div class="col-12 d-flex justify-content-end">

      <div class="mt-2 mx-2">
        <lib-anac-button [size]="buttonSize.md" [color]="themeColor.primary" [outline]="true" [disabled]="false"
          (click)="clearFilter()">
          {{ 'pulisci' | translate }}
        </lib-anac-button>
      </div>
      <div class="mt-2 mx-2">
        <lib-anac-button [size]="buttonSize.md" [color]="themeColor.primary">
          {{ 'cerca' | translate }}
        </lib-anac-button>
      </div>
    </div>
  </div>
</lib-anac-card>
  `;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }

  clearFilter() {
    this.cFiscaleFilter = '';
    this.emailFilter = '';
    this.sessoFilter = '';
  }

  ngOnInit() {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  routingTabella() {
    const path = '/starter-kit';
    this.router.navigate([path + '/tabella']);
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
