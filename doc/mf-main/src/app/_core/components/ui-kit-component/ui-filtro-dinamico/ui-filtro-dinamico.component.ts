import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-filtro-dinamico',
  templateUrl: './ui-filtro-dinamico.component.html',
  styleUrls: ['./ui-filtro-dinamico.component.scss']
})
export class UiFiltroDinamicoComponent implements OnInit{

  codePage = '';

  orderOption = [{
    name: this.localizationService.translate('ordine crescente'), value: null
  },
  { name: this.localizationService.translate('ordine decrescente'), value: null }
  ];

  orderOptionServizioPadre = [
    { name: this.localizationService.translate('Servizio 1'), value: null },
    { name: this.localizationService.translate('Servizio 2'), value: null }
  ];

  filterOption = [
    { name: this.localizationService.translate('Categoria 1'), value: null },
    { name: this.localizationService.translate('Categoria 2'), value: null }
  ] as any;

  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) { }


  codeTS = `
  orderOption = [{
    name: this.localizationService.translate('ordine crescente'), value: null },
  { name: this.localizationService.translate('ordine decrescente'), value: null }];

  orderOptionServizioPadre = [
    { name: 'Servizio 1', value: null },
    { name: 'Servizio 2', value: null }];

  filterOption = [
    { name: 'Categoria 1', value: null },
    { name: 'Categoria 2', value: null }
  ] as any;
  `;

  codeHTML = `
  <lib-anac-filtri-dinamici>
  <div class="col-lg-3 col-md-6 col-12" id="orderSection">
    <div class="form-group">
        <label role="region" aria-label="ordina per" for="sortBySelect"></label>
        <ng-select role="region" aria-label="opzioni ordinamento" [placeholder]="'ordina per' |
    translate " id="order" #FilterSection [searchable]="false" [clearable]="false"
            name="order" title="order" class="selectW" labelForId="sortBySelect">
            <ng-option *ngFor="let opt of orderOption" [value]="opt.value">
                {{opt.name}}
            </ng-option>
        </ng-select>
    </div>
</div>

<div class="col-lg-3 col-md-6  col-12" id="filterSection">
    <div class="form-group">
        <label role="region" aria-label="servizi per" for="filterSelect"></label>
        <ng-select role="region" aria-label="opzioni ruolo" id="filter" #FilterSection [searchable]="true"
            [clearable]="false" name="filterOption" title="filter"
            class="selectW" labelForId="filterSelect" [placeholder]="'categoria' |
        translate ">
            <ng-option *ngFor="let opt of filterOption" [value]="opt.prop" selected>
                {{opt.name}}
            </ng-option>
        </ng-select>
    </div>
</div>

<div class="col-lg-3 col-md-6  col-12" id="orderSectionCategory">
    <div class="form-group">
        <label role="region" aria-label="ordina per cat" for="sortBySelectCat"></label>
        <ng-select role="region" aria-label="opzioni ordinamento cat" [placeholder]="'servizioCat' |
    translate " id="order" #FilterSectionCat [searchable]="true" [clearable]="true"
            name="order" title="order"  class="selectW"
            labelForId="sortBySelectCat">
            <ng-option *ngFor="let opt of orderOptionServizioPadre" [value]="opt.value">
                {{opt.name}}
            </ng-option>
        </ng-select>
    </div>
</div>

<div class="col-lg-3 col-md-6  col-12">
    <div class="form-group">
        <div class="input-group">
            <div class="input-group-prepend">
                <div class="input-group-text">
                    <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor"
                        class="bi bi-search" viewBox="0 0 16 16">
                        <path
                            d="M11.742 10.344a6.5 6.5 0 1 0-1.397 1.398h-.001c.03.04.062.078.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1.007 1.007 0 0 0-.115-.1zM12 6.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 0 1 11 0z" />
                    </svg>
                </div>
            </div>
            <input maxlength="20" #item [placeholder]="'cerca' |
            translate "
                type="text" class="form-control" />
        </div>
    </div>
</div>
</lib-anac-filtri-dinamici>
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
