import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-paletta',
  templateUrl: './ui-paletta.component.html',
  styleUrls: ['./ui-paletta.component.scss'],
})
export class UiPalettaComponent implements OnInit {
  codePage = '';
  constructor(private activateRoute: ActivatedRoute,
    ) { }

  ngOnInit(): void {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }
}
