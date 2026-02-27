import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  ButtonSize,
  PopoverInfoOptions,
  ThemeColor
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-popover-info',
  templateUrl: './ui-popover-info.component.html',
  styleUrls: ['./ui-popover-info.component.scss'],
})
export class UiPopoverInfoComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  codeTS = `
  // ui-popover.component.ts
  pOptions = new PopoverInfoOptions();
  constructor() {
    this.pOptions.label = 'PROVA POPOVER';
    this.pOptions.labelPopover = 'Prova titolo popover';
    this.pOptions.body = 'Prova body popover';
    this.pOptions.position = 'top';
  }
  `;
  codeHTML = `
  <!-- UI-POPOVER  ui-popover.component.html -->

  <div class="d-flex justify-content-center mt-5">
    <lib-anac-popover-info [options]="pOptions"></lib-anac-popover-info>
  </div>
  <!-- UI-POPOVER -->
`;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  pOptions = new PopoverInfoOptions();

  constructor(
    private localizationService: LocalizationService,
    private logger: NGXLogger,
    private activateRoute: ActivatedRoute,
  ) {
    this.pOptions.label = this.localizationService.translate(
      'ui-module.PopInfoLabel'
    );
    this.pOptions.labelPopover = this.localizationService.translate(
      'ui-module.PopInfoTitleLabel'
    );
    this.pOptions.body = this.localizationService.translate(
      'ui-module.PopInfoBody'
    );
    this.pOptions.position = 'top';
  }

  ngOnInit(): void {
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
