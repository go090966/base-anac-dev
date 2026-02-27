import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacLibToastService,
  AnacOptionStepper,
  ButtonSize,
  ThemeColor
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-stepper',
  templateUrl: './ui-stepper.component.html',
  styleUrls: ['./ui-stepper.component.scss'],
})
export class UiStepperComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';

  codeTS = `

  // ui-stepper.component.ts
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  option = new AnacOptionStepper();
  step = 1;
  check2 = false;
  constructor() {
  }

  ngOnInit(): void {
    this.initStepper();
  }

  handleStep(event: number) {
    this.step = event;
    this.validityStep();
  }

  changed(evt: any) {
    this.check2 = evt.target.checked;
    this.validityStep();
  }

  validityStep() {
    switch (this.step) {
      case 1:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
      case 2:
        this.option.blockNext = !this.check2; // disabilito avanti se non è è attiva checkbox
        this.option.blockPrevious = false;
        break;
      case 3:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
      default:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
    }
  }

  initStepper() {
    const stepper = ['Step 1 ', 'Step 2', 'Step 3'];  // stepper label
    this.option.clickable = true; // stepper cliccabili
    this.option.stepperLabel = stepper; // label
  }
  `;
  codeHTML = `
  <!-- UI-STEPPER  ui-stepper.component.html -->
  <lib-anac-stepper [option]="option" (handleStepper)="handleStep($event)" [step]="step">
      <div [ngSwitch]="step" class="pt-1">
          <div *ngSwitchCase="1">
              <lib-anac-card> Step 1 Works </lib-anac-card>
          </div>
          <div *ngSwitchCase="2">
              <lib-anac-card>
                  <div>Step 2 Works</div>
                  <div class="m-5">
                      <div class="form-check">
                          <input id="checkbox1" type="checkbox" [checked]="check2" (change)="changed($event)">
                          <label for="checkbox1">Cliccami per andare avanti</label>
                      </div>
                  </div>
              </lib-anac-card>
          </div>
          <div *ngSwitchCase="3">
              <lib-anac-card>  Step 3 Works </lib-anac-card>
          </div>
          <div *ngSwitchDefault>
              <lib-anac-card>  404  </lib-anac-card>
          </div>
      </div>
  </lib-anac-stepper>
  <!-- UI-STEPPER -->`;

  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  option = new AnacOptionStepper();
  step = 1;
  check2 = false;
  constructor(
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) { }

  ngOnInit(): void {
    this.initStepper();
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  handleStep(event: number) {
    this.step = event;
    this.validityStep();
  }

  changed(evt: any) {
    this.check2 = evt.target.checked;
    this.validityStep();
  }

  validityStep() {
    switch (this.step) {
      case 2:
        this.option.blockNext = !this.check2; // disabilito avanti se non è è attiva checkbox
        this.option.blockPrevious = false;
        break;
      case 1:
      case 3:
      default:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
    }
  }

  initStepper() {
    const stepper = ['Step 1 ', 'Step 2', 'Step 3']; // stepper label
    this.option.clickable = true; // stepper cliccabili
    this.option.stepperLabel = stepper; // label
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
