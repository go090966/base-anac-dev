import { ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';
import { assetUrl } from 'src/single-spa/asset-url';
@Component({
  selector: 'anac-ui-kit-ui-spinner',
  templateUrl: './ui-spinner.component.html',
  styleUrls: ['./ui-spinner.component.scss'],
})
export class UiSpinnerComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';

  codeTS = `

  // app.module.ts
  // 1. inserire il componente <anac-app-loader></anac-app-loader> nella root dell'applicazione
  // 2. Aggiungere HTTP_INTERCEPTORS nei providers nel modulo:
  providers: [
    { provide: HTTP_INTERCEPTORS, useClass: LoaderInterceptorService, multi: true },
  ],
  `;

  codeHTML = `
  <anac-app-loader></anac-app-loader>
  `;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  constructor(
    private activateRoute: ActivatedRoute,
  ) { }
  config: any;

  ngOnInit(): void {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  getPathApp(path: string) {
    return assetUrl(path);
  }

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }
}
