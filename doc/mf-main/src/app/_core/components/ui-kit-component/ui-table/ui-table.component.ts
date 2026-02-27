import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacColumn,
  AnacLibToastService,
  AnacOptionPagination,
  AnacOptionTable,
  AnacRowTable,
  AnacTableAction,
  ButtonSize,
  ModalAnacService,
  ThemeColor
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-table',
  templateUrl: './ui-table.component.html',
  styleUrls: ['./ui-table.component.scss'],
})
export class UiTableComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  codeTS = `
  // ui-table.component.ts

  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  optionPagination = new AnacOptionPagination();
  optionTable = new AnacOptionTable();
  lista = [] as any;

  constructor(
        private router: Router,
        private genericModalService: ModalAnacService
      ) { }


  ngOnInit(): void {
    this.mockTable();
    this.popolaTabella(this.getLista());
  }

  popolaTabella(lista: any) {

    this.optionTable.tableSize = 'xs';
    this.optionTable.pagination = true;

    this.optionTable.labelColumns = ['#', 'Titolo', 'Numero'];

    this.optionTable.actions = true;

    this.optionTable.colors = 'headerLight';

    this.optionTable.borders = false;


    const rows = new Array<AnacRowTable>();
    lista.forEach((elem: any, index: number) => {

      const funzioneLogga = async (): Promise<void> => {
        this.logMessage('funzione custom table');
      };

      const funzioneModale = async (): Promise<void> => {
        this.genericModalService.openModalErrore('Attenzione, questa modale ti porterà alla HOME');
      };

      const anacRowTable = new AnacRowTable();
      const row = new Array<AnacColumn>();

      // id
      const colID = new AnacColumn();
      colID.value = elem.id;
      colID.type = 'number';
      colID.tooltipLabel = 'TooltipLabel';
      colID.tooltipPlacement = 'top';
      row.push(colID);


      // titolo
      const colTitolo = new AnacColumn();
      colTitolo.value = elem.titolo;
      colTitolo.type = 'string';
      colTitolo.tooltipLabel = 'TooltipLabel';
      colTitolo.tooltipPlacement = 'top';
      row.push(colTitolo);

      // currency
      const colNumero = new AnacColumn();
      colNumero.value = elem.numero;
      colNumero.type = 'currency';
      colNumero.tooltipLabel = 'TooltipLabel';
      colNumero.tooltipPlacement = 'top';
      row.push(colNumero);



      anacRowTable.values = row;

      // azioni riga
      const actions = new Array();

      const action1 = new AnacTableAction();
      action1.label = 'Home';
      action1.action = funzioneModale;
      actions.push(action1);

      if (index % 2) {
        const action2 = new AnacTableAction();
        action2.label = 'Logga';
        action2.action = funzioneLogga;
        actions.push(action2);
      }


      anacRowTable.actions = actions;
      rows.push(anacRowTable);
    });
    this.optionTable.row = rows;
  }

  handlePagination(event: AnacOptionPagination) {
    this.optionPagination = event;
    this.popolaTabella(this.getLista());
  }

  mockTable() {
    for (let index = 0; index < 50; index++) {
      const element = { id: index, titolo: 'titolo' + index, numero: (index * 120.51) };
      this.lista.push(element);
    }
  }

  logMessage(m: string) {
  }

  getLista() {
    this.optionPagination.collectionSize = this.lista?.length;
    const lista = this.lista
      ?.slice(
        (this.optionPagination.page - 1) * Number(this.optionPagination.pageSize),
        (this.optionPagination.page - 1) * Number(this.optionPagination.pageSize) + Number(this.optionPagination.pageSize)
      );
    return lista;
  }`;

  codeHTML = `
  <!-- UI-TABLE  ui-table.component.html -->
  <lib-anac-table
        [optionPagination]="optionPagination"
        (pageChange)="handlePagination($event)"
        [option]="optionTable">
    </lib-anac-table>
    <!-- UI-TABLE -->`;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  optionPagination = new AnacOptionPagination();
  optionTable = new AnacOptionTable();
  lista = [] as any;

  constructor(
    private router: Router,
    private genericModalService: ModalAnacService,
    private localizationService: LocalizationService,
    private logger: NGXLogger,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) {
    this.optionPagination.language = this.localizationService.getLang();
  }

  ngOnInit(): void {
    this.mockTable();
    this.popolaTabella(this.getLista());
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  popolaTabella(lista: any) {
    // definisco la paginazione
    this.optionTable.tableSize = 'xs';
    this.optionTable.pagination = true;
    // definisco le label delle colonne e l'ordinamento
    this.optionTable.labelColumns = [
      { id: 'id', label: '#', order: false },
      { id: 'titolo', label: this.localizationService.translate('Titolo'), order: true },
      { id: 'numero', label: this.localizationService.translate('Numero'), order: true, def: true },
    ];
    // definisco che ci saranno delle action per le sinole colonne
    this.optionTable.actions = true;
    // definisco il colore della tabella e/o Header
    this.optionTable.colors = 'alternate';
    // definisco i bordi della tabella
    this.optionTable.borders = false;
    this.optionTable.scrollable = true;
    // definisco la lingua
    this.optionTable.language = this.localizationService.getLang();

    // imposto le singole colonne della signola row
    const rows = new Array<AnacRowTable>();
    lista.forEach((elem: any, index: number) => {
      const funzioneLogga = async (): Promise<void> => {
      };

      const funzioneModale = async (): Promise<void> => {
        this.genericModalService.openModalErrore(
          'Attenzione, questa modale ti porterà alla HOME'
        );
      };

      const anacRowTable = new AnacRowTable();
      const row = new Array<AnacColumn>();
      // id
      const colID = new AnacColumn();
      colID.value = elem.id;
      colID.type = 'number';
      colID.tooltipLabel = 'TooltipLabel';
      colID.tooltipPlacement = 'top';
      row.push(colID);

      // titolo
      const colTitolo = new AnacColumn();
      colTitolo.value = elem.titolo;
      colTitolo.type = 'string';
      colTitolo.tooltipLabel = 'TooltipLabel';
      colTitolo.tooltipPlacement = 'top';
      row.push(colTitolo);

      // currency
      const colNumero = new AnacColumn();
      colNumero.value = elem.numero;
      colNumero.type = 'currency';
      colNumero.tooltipLabel = 'TooltipLabel';
      colNumero.tooltipPlacement = 'top';
      row.push(colNumero);

      anacRowTable.values = row;

      // azioni riga
      const actions = new Array();

      const action1 = new AnacTableAction();
      action1.label = 'Home';
      action1.action = funzioneModale;
      actions.push(action1);

      if (index % 2) {
        const action2 = new AnacTableAction();
        action2.label = 'Logga';
        action2.action = funzioneLogga;
        actions.push(action2);
      }
      anacRowTable.actions = actions;
      rows.push(anacRowTable);
    });
    this.optionTable.row = rows;
  }

  handlePagination(event: AnacOptionPagination) {
    this.optionPagination = event;
    this.popolaTabella(this.getLista());
  }

  mockTable() {
    for (let index = 0; index < 50; index++) {
      const element = {
        id: index,
        titolo: 'titolo' + index,
        numero: index * 120.51,
      };
      this.lista.push(element);
    }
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

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }

  handleChangeOrderTab1(event: any) {
    // ordinamento custom, ma si potrebbe richiamare API
    this.lista = this.sort(this.lista, event.id, event.order);
    this.popolaTabella(this.getLista());
  }

  sort(array: any, campo: any, sort: 'asc' | 'desc') {
    switch (sort) {
      case 'asc':
        array.sort((a: any, b: any) =>
          a[campo.toString()].toString().localeCompare(b[campo.toString()])
        );
        break;
      case 'desc':
        array.sort((a: any, b: any) =>
          b[campo.toString()].toString().localeCompare(a[campo.toString()])
        );
        break;
      default:
        array.sort((a: any, b: any) =>
          a[campo.toString()].toString().localeCompare(b[campo.toString()])
        );
        break;
    }
    return array;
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
