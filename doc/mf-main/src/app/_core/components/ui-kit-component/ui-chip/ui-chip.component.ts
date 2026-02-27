import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, ButtonSize, ChipOptions, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-chip',
  templateUrl: './ui-chip.component.html',
  styleUrls: ['./ui-chip.component.scss'],
})
export class UiChipComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  codeTS = `
  // ui-chip.component.ts
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;
  cpOpt = new ChipOptions();
  cpOpt2 = new ChipOptions();
  cpOpt3 = new ChipOptions();
  cpOpt4 = new ChipOptions();
  cpOptColor = new ChipOptions();
  cpOptColor1 = new ChipOptions();
  cpOptColor2 = new ChipOptions();
  cpOptColor3 = new ChipOptions();
  cpOptColor4 = new ChipOptions();
  closableChips = [{id: '255', label: 'etichetta1'}, {id: '256', label: 'etichetta2'}, {id: '257', label: 'etichetta3'}, {id: '258', label: 'etichetta4'}];

  constructor() {
    this.initOpts();
   }

  initOpts(){

    this.cpOpt2.icon = true;
    this.cpOpt3.icon = true;
    this.cpOpt3.closable = true;
    this.cpOpt3.disabled = true;
    this.cpOpt4.icon = true;
    this.cpOpt4.large = true;
    this.cpOpt4.closable = true;
    this.cpOptColor.color = 'primary';
    this.cpOptColor1.color = 'secondary';
    this.cpOptColor2.color = 'success';
    this.cpOptColor3.color = 'danger';
    this.cpOptColor3.icon = true;
    this.cpOptColor4.color = 'warning';
  }

  handleClose(event: any){
  }
  handleCloseEvent(event: any){
    const chip = event;
    const find = this.closableChips.find(c => c.id === chip.id && c.label === chip.label);

    if (find){
      const index = this.closableChips.indexOf(find);
      if (index >= 0){
        this.closableChips.splice(index, 1);
      }
    }
  }
  `;
  codeHTML = `
  <!-- UI-CHIP  ui-chip.component.html -->
  <div class="row d-flex justify-content-center mb-2">
  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOpt" [label]="'Chip1'" (deleteChip)="handleClose($event)"></lib-anac-chip>
      </div>
  </div>
  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOpt2" [label]="'Chip2'" (deleteChip)="handleClose($event)"></lib-anac-chip>
      </div>
  </div>

  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOpt3" [label]="'Chip3'" (deleteChip)="handleClose($event)"></lib-anac-chip>
      </div>
  </div>

  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOptColor" [label]="'ChipColor'" (deleteChip)="handleClose($event)">
          </lib-anac-chip>
      </div>
  </div>

  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOptColor1" [label]="'ChipColor1'" (deleteChip)="handleClose($event)">
          </lib-anac-chip>
      </div>
  </div>

  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOptColor2" [label]="'ChipColor2'" (deleteChip)="handleClose($event)">
          </lib-anac-chip>
      </div>
  </div>

  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOptColor3" [label]="'ChipColor3'" (deleteChip)="handleClose($event)">
          </lib-anac-chip>
      </div>
  </div>

  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOptColor4" [label]="'ChipColor4'" (deleteChip)="handleClose($event)">
          </lib-anac-chip>
      </div>
  </div>

  <div class="chop col d-flex justify-content-center">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip (deleteChip)="handleClose($event)"></lib-anac-chip>
      </div>
  </div>


  <div class="chop col d-flex justify-content-center" *ngFor="let chip of closableChips">
      <div class="d-flex align-items-center mt-1 ms-2 me-2">
          <lib-anac-chip [option]="cpOpt4" [label]="chip.label" [id]="chip.id"
              (deleteChip)="handleCloseEvent($event)">
          </lib-anac-chip>
      </div>
  </div>
</div>`;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;
  cpOpt = new ChipOptions();
  cpOpt2 = new ChipOptions();
  cpOpt3 = new ChipOptions();
  cpOpt4 = new ChipOptions();
  cpOptColor = new ChipOptions();
  cpOptColor1 = new ChipOptions();
  cpOptColor2 = new ChipOptions();
  cpOptColor3 = new ChipOptions();
  cpOptColor4 = new ChipOptions();
  closableChips = [
    { id: '255', label: 'etichetta1' },
    { id: '256', label: 'etichetta2' },
    { id: '257', label: 'etichetta3' },
    { id: '258', label: 'etichetta4' },
  ];

  constructor(
    private logger: NGXLogger,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
    private localizationService: LocalizationService,
  ) {
    this.initOpts();
  }

  ngOnInit(): void {
    this.initCode();
  }


  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  initOpts() {
    this.cpOpt2.icon = true;
    this.cpOpt3.icon = true;
    this.cpOpt3.closable = true;
    this.cpOpt3.disabled = true;
    this.cpOpt4.icon = true;
    this.cpOpt4.large = true;
    this.cpOpt4.closable = true;
    this.cpOptColor.color = 'primary';
    this.cpOptColor1.color = 'secondary';
    this.cpOptColor2.color = 'success';
    this.cpOptColor3.color = 'danger';
    this.cpOptColor3.icon = true;
    this.cpOptColor4.color = 'warning';
  }

  handleClose(event: any) {
    this.logger.info(event);
  }
  handleCloseEvent(event: any) {
    const chip = event;
    const find = this.closableChips.find(
      (c) => c.id === chip.id && c.label === chip.label
    );
    if (find) {
      const index = this.closableChips.indexOf(find);
      if (index >= 0) {
        this.closableChips.splice(index, 1);
      }
    }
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
