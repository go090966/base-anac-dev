import { LocalizationService } from '@anacnpm/anac-lib-language';
import { ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute, Router } from '@angular/router';
import { CONSTANTS } from 'src/app/_shared/constants';


@Component({
  selector: 'ui-kit-app-ui-esempio-form',
  templateUrl: './ui-esempio-form.component.html',
  styleUrls: ['./ui-esempio-form.component.scss']
})
export class UiEsempioFormComponent implements OnInit{


  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';

  constructor(
    private localizationService: LocalizationService,
    private router: Router,
    private activateRoute: ActivatedRoute,
  ) { }

  routingForm() {
    const path = '/starter-kit';
    this.router.navigate([path + '/form']);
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
