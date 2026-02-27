import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'ui-kit-app-ui-home',
  templateUrl: './ui-home.component.html',
  styleUrls: ['./ui-home.component.scss']
})
export class UiHomeComponent implements OnInit {
  codePage = '';

  constructor(private activateRoute: ActivatedRoute,) { }

  ngOnInit(): void {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

}
