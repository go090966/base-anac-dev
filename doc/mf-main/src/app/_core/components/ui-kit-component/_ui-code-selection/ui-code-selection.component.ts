import { ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, EventEmitter, Input, Output } from '@angular/core';

@Component({
  selector: 'ui-code-selection',
  templateUrl: './ui-code-selection.component.html',
  styleUrls: ['./ui-code-selection.component.scss'],
})
export class UiCodeSelectionComponent {
  @Input() id = 'ui-code';
  @Input() currentMode: any = SezioneModel.descrizione;
  @Output() selectMode = new EventEmitter<any>();
  html = SezioneModel.html;
  ts = SezioneModel.ts;
  descrizione = SezioneModel.descrizione;
  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  selezionaSezione(sezione: SezioneModel) {
    this.currentMode = sezione;
    this.selectMode.emit(SezioneModel[sezione]);
  }
}

export enum SezioneModel {
  'descrizione',
  'ts',
  'html',
}
