import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacOptionSidebar, ButtonSize, SidebarField, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { NGXLogger } from 'ngx-logger';
import { ConfigService } from 'src/app/_core/services/config.service';
import { SidebarService } from 'src/app/_core/services/sidebar.service';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-router-outlet',
  templateUrl: './ui-router-outlet.component.html',
  styleUrls: ['./ui-router-outlet.component.scss'],
})
export class UiRouterOutletComponent implements OnInit {

  static path = '/' + CONSTANTS.PATH_HOME + '/ui-kit';



  menuSelected = '';
  screenMobile = false;
  option = this.sidebarService.option;

  codePage = '';

  constructor(
    private configFile: ConfigService,
    private localizationService: LocalizationService,
    private activatedRoute: ActivatedRoute,
    private sidebarService: SidebarService
  ){
    this.initCode();
    const comp = this.activatedRoute?.snapshot?.queryParamMap?.get('component');
  }

  ngOnInit(): void {
    this.sidebarService.initSidebar();
  }

  initCode() {
    this.activatedRoute?.data?.subscribe((val: any) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }


}
