import { ActivatedRoute } from '@angular/router';
import { Component, OnInit } from '@angular/core';
import { CONSTANTS } from 'src/app/_shared/constants';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { LocalizationService } from '@anacnpm/anac-lib-language';

@Component({
  selector: 'ui-kit-app-ui-torna-indietro',
  templateUrl: './ui-torna-indietro.component.html',
  styleUrls: ['./ui-torna-indietro.component.scss']
})
export class UiTornaIndietroComponent implements OnInit {

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  constructor(
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
    private localizationService: LocalizationService,
    ) { }
  codeTS = `
  //
  `;
  codeHTML = `
  <!-- UI-TORNA-INDIETRO  ui-torna-indietro.component.html -->
  <!-- Componente link -->
  <lib-anac-torna-indietro [testo]="'Torna Indietro'"></lib-anac-torna-indietro>
  <!-- Componente button solo icona -->
  <lib-anac-torna-indietro [btn]="true"></lib-anac-torna-indietro>
  <!-- Componente button con testo -->
  <lib-anac-torna-indietro [btn]="true" [testo]="'Torna Indietro'"></lib-anac-torna-indietro>
  <!-- UI-TORNA-INDIETRO -->
  `;

  codePage = '';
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
