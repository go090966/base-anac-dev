import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, AvvisoInformativoModel } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-avviso-informativo',
  templateUrl: './ui-avviso-informativo.component.html',
  styleUrls: ['./ui-avviso-informativo.component.scss']
})
export class UiAvvisoInformativoComponent implements OnInit {

  avvisoInformativo = new AvvisoInformativoModel();
  codePage = '';
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) { }

  codeTS = `
  ngOnInit(): void {
    this.avvisoInformativo.dataInizio='2022-02-01T11:00:00.000+00:00';
    this.avvisoInformativo.dataFine='2323-02-01T11:00:00.000+00:00';
    this.avvisoInformativo.disabilita = false;
    this.avvisoInformativo.titolo = 'Lorem Ipsum';
    this.avvisoInformativo.testo = '<strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry\'s standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing software like Aldus PageMaker including versions of Lorem Ipsum.';
  }
  `;

  codeHTML = `
  <lib-anac-avviso-informativo
  [titoloAlert]="'AvvisoInformativo' | translate"
  [avvisoInformativo]="avvisoInformativo"
  ></lib-anac-avviso-informativo>
  `;

  ngOnInit(): void {
    this.initCode();
    this.avvisoInformativo.dataInizio = '2023-02-04T11:00:00.000+00:00';
    this.avvisoInformativo.dataFine = '2999-02-04T11:00:00.000+00:00';
    this.avvisoInformativo.disabilita = false;
    this.avvisoInformativo.titolo = 'Lorem Ipsum';
    this.avvisoInformativo.testo = '<strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the industry\'s standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting, remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing Lorem Ipsum passages, and more recently with desktop publishing software like Aldus PageMaker including versions of Lorem Ipsum.';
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
