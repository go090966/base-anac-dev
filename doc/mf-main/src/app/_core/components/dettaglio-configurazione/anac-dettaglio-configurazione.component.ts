import { LocalizationService } from '@anacnpm/anac-lib-language';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { CONSTANTS } from 'src/app/_shared/constants';
import { ConfigService } from '../../services/config.service';

@Component({
  selector: 'ui-kit-app-dettaglio-configurazione',
  templateUrl: './anac-dettaglio-configurazione.component.html',
  styleUrls: ['./anac-dettaglio-configurazione.component.scss'],
})
export class AnacDettaglioConfigurazioneComponent implements OnInit {
  funcionService =
    'export function appInit(appConfigService: ConfigService) {<br>&nbsp;&nbsp;  return () => appConfigService.init(); <br>  } ';
  configImport =
    ' { provide: APP_INITIALIZER, useFactory: appInit, multi: true, deps: [ConfigService] } ';
  imagePipe = '<img  [src]="\'img/anac-image.png\' | assetUrl" />';
  appModuleHref = '{ provide: APP_BASE_HREF, useValue: \'/\'  }';
  stringCodiceRoute =
    '{ <br>&nbsp;&nbsp;  path: \'ui-kit\',<br>&nbsp;&nbsp;  component: ContentComponent,<br>&nbsp;&nbsp;  children: [<br>&nbsp;&nbsp;&nbsp;  { path: \'\', component: Component } ,<br>&nbsp;&nbsp;&nbsp;  { path: \'**\', component: EmptyRouteComponent }<br>&nbsp;&nbsp; ]<br>&nbsp;&nbsp;  } , <br>&nbsp;&nbsp; { path: \'**\', component: EmptyRouteComponent }';

  lang = '';
  constructor(
    private activateRoute: ActivatedRoute,
    private configFile: ConfigService,
    private localizationService: LocalizationService
  ) {
    this.lang = this.localizationService.getLang();
  }

  pathHome = CONSTANTS.PATH_HOME;
  codePage = '';

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }
  ngOnInit(): void {
    this.initCode();
  }
}
