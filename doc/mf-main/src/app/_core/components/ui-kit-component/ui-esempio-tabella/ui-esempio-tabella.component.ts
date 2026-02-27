import { LocalizationService } from '@anacnpm/anac-lib-language';
import { ThemeColor, ButtonSize } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-esempio-tabella',
  templateUrl: './ui-esempio-tabella.component.html',
  styleUrls: ['./ui-esempio-tabella.component.scss']
})
export class UiEsempioTabellaComponent implements OnInit{

  codePage = '';
  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  constructor(
    private localizationService: LocalizationService,
    private router: Router,
    private activateRoute: ActivatedRoute,
  ) { }

  routingTabella() {
    const path = '/starter-kit';
    this.router.navigate([path + '/tabella']);
  }

  ngOnInit() {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

}
