import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacLibToastService,
  AnacOptionPagination,
  AnacOptionTable,
  ButtonSize,
  ThemeColor
} from '@anacnpm/anac-lib-ui-kit';
import {
  AfterContentChecked,
  ChangeDetectorRef,
  Component,
  OnInit
} from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-pagination',
  templateUrl: './ui-pagination.component.html',
  styleUrls: ['./ui-pagination.component.scss'],
})
export class UiPaginationComponent implements OnInit, AfterContentChecked {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  optionTable = new AnacOptionTable();
  optionPagination = new AnacOptionPagination();
  lista = [] as any;
  codePage = '';
  codeTS = `
  // ui-pagination.component.ts
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  optionTable = new AnacOptionTable();
  optionPagination = new AnacOptionPagination();
  lista = [] as any;
  ngOnInit(): void {
    for (let index = 0; index < 50; index++) {
      const element = { id: index, titolo: 'titolo' + index, numero: index * 15.15, data: '12/12/1999', flag: index % 2 };
      this.lista.push(element);
    }

    this.optionPagination.numOfPageSize = [10, 20, 30];
    this.optionPagination.numOfPageSize = [10, 20, 30];
    this.optionTable.tableSize = 'lg';
    this.optionTable.scrollable = true;
    this.optionTable.labelColumns = ['Label 1', 'Label 2', 'Label 3', 'Label 4', 'Label 5'];
  }

  getLista() {
    this.optionPagination.collectionSize = this.lista?.length;
    const lista = this.lista
      ?.slice(
        (this.optionPagination.page - 1) * Number(this.optionPagination.pageSize),
        (this.optionPagination.page - 1) * Number(this.optionPagination.pageSize) + Number(this.optionPagination.pageSize)
      );
    return lista;
  }

  handlePagination(event: AnacOptionPagination) {
    this.optionPagination = event;
  }
  `;
  codeHTML = `

  <!-- UI-PAGINATION  ui-pagination.component.html -->
  <div class="mt-5">
    <lib-anac-table [optionPagination]="optionPagination" (pageChange)="handlePagination($event)"
      [option]="optionTable">

      <tr class="clickable" *ngFor="let list of getLista()">
          <td style="min-width: 160px; vertical-align: middle;">
              {{list.id}}
          </td>
          <td style="min-width: 160px; vertical-align: middle;">
              <span class="titoloOpera">{{list.titolo}}</span>
          </td>
          <td style="min-width: 160px; vertical-align: middle;">
              {{list.numero}}
          </td>
          <td style="min-width: 160px; vertical-align: middle;">
              {{list.data}}
          </td>
          <td style="min-width: 160px; vertical-align: middle;">
              {{list.flag}}
          </td>
      </tr>
    </lib-anac-table>
    <div class="d-flex justify-content-center p-2">
      <!-- Paginazione -->
      <lib-anac-pagination [option]="optionPagination" (pageChange)="handlePagination($event)">
      </lib-anac-pagination>
    </div>
  </div>
  <!-- UI-PAGINATION -->

  `;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  constructor(
    private ref: ChangeDetectorRef,
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) { }

  ngAfterContentChecked(): void {
    this.ref.detectChanges();
  }

  ngOnInit(): void {
    for (let index = 0; index < 50; index++) {
      const element = {
        id: index,
        titolo: this.localizationService.translate('Titolo') + index,
        numero: index * 15.15,
        data: '12/12/1999',
        flag: index % 2,
      };
      this.lista.push(element);
    }
    this.initCode();
    this.optionPagination.numOfPageSize = [10, 20, 30];
    this.optionPagination.numOfPageSize = [10, 20, 30];
    this.optionPagination.language = this.localizationService.getLang();
    this.optionTable.tableSize = 'lg';
    this.optionTable.scrollable = true;
    this.optionTable.labelColumns = [
      { id: 'id_label_1', label: 'Label 1' },
      { id: 'id_label_2', label: 'Label 2' },
      { id: 'id_label_3', label: 'Label 3' },
      { id: 'id_label_4', label: 'Label 4' },
      { id: 'id_label_5', label: 'Label 5' },
    ];
  }


  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  getLista() {
    this.optionPagination.collectionSize = this.lista?.length;
    const lista = this.lista?.slice(
      (this.optionPagination.page - 1) * Number(this.optionPagination.pageSize),
      (this.optionPagination.page - 1) *
      Number(this.optionPagination.pageSize) +
      Number(this.optionPagination.pageSize)
    );
    return lista;
  }

  handlePagination(event: AnacOptionPagination) {
    this.optionPagination = event;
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
