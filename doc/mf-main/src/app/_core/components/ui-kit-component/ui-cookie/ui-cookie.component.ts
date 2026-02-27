import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacCookieService,
  AnacLibToastService,
  ButtonSize,
  ThemeColor,
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';
@Component({
  selector: 'anac-ui-kit-ui-cookie',
  templateUrl: './ui-cookie.component.html',
  styleUrls: ['./ui-cookie.component.scss'],
})
export class UiCookieComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  codeTS = `

// inserire il componente <anac-app-cookie></anac-app-cookie> nella root del progetto

  `;
  codeHTML = `
  <!-- UI-COOKIE  ui-cookie.component.html -->
  <anac-app-cookie [option]="option">{{'Cookie'|translate}}</anac-app-cookie>
`;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;
  show = false;

  constructor(
    private cookieService: AnacCookieService,
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) { }

  ngOnInit(): void {
    this.initCode();
  }


  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  apri() {
    this.cookieService.setCookie(false);
    this.show = true;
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
