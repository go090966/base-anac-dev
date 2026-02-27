import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-prova-route',
  templateUrl: './ui-prova-route.component.html',
  styleUrls: ['./ui-prova-route.component.scss'],
})
export class UiProvaRouteComponent implements OnInit {
  pathHome = CONSTANTS.PATH_HOME;
  codePage = '';
  constructor(
    private activatedRoute: ActivatedRoute
  ) {
    this.initCode();
  }

  initCode() {
    this.activatedRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }
  ngOnInit(): void {
  }
}
