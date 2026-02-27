import { ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-breadcrumb',
  templateUrl: './ui-breadcrumb.component.html',
  styleUrls: ['./ui-breadcrumb.component.scss'],
})
export class UiBreadcrumbComponent implements OnInit {

  pathHome = CONSTANTS.PATH_HOME;
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  codeTS = `
  // in routing.module.ts (o nei routing dell'applicativo) aggiungere:  data: { breadcrumb: 'LABEL' }
  const routes: Routes = [
    {
      path: CONSTANTS.PATH_HOME, data: { breadcrumb: 'HomePage' },
      component: ContentComponent,
      children: [
        { path: '', component: AnacDettaglioConfigurazioneComponent },
        {
          path: 'path', data: {breadcrumb: 'breadcrumb.label'},
          loadChildren: () => import('./_core/components/ui-kit-component/ui.module').then((m) => m.UiModule)
        },
        { path: '**', component: EmptyRouteComponent }
      ]
    },
    { path: '**', component: EmptyRouteComponent }
  ];

  `;
  codeHTML = `
  <!-- UI-BREADCRUMB
  Inserire il componente lib-anac-breadcrumb dove si vuole visualizzare il breadcrumb
  -->
  <lib-anac-breadcrumb></lib-anac-breadcrumb>
  `;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  constructor(
    private activateRoute: ActivatedRoute,
  ) {

  }

  ngOnInit() {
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
}
