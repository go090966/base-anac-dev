import { Component, EventEmitter, Input, Output } from '@angular/core';
import { UtilityService } from '../../../_services/utility.service';
import { ButtonSize } from '../../anac-button/models/button-size';
import { ThemeColor } from '../../anac-button/models/theme-colors';
import { AnacOptionStepper } from '../model/anac-option-stepper';

@Component({
  selector: 'lib-anac-stepper',
  templateUrl: './anac-stepper.component.html',
  styleUrls: ['./anac-stepper.component.scss']
})
export class AnacStepperComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() option: AnacOptionStepper;
  @Input() step: number;
  @Output() handleStepper = new EventEmitter<number>();

  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  @Input() next = 'Avanti';
  @Input() prev = 'Indietro';
  constructor(
    private utilityService: UtilityService,
  ) {
    if (!this.step || this.step < 1) {
      this.step = 1;
    }
    this.emitStepper();
  }


  clickStepper(s) {
    if (this.option?.clickable) {
      if (s > this.step) {
        const blockNext = this.getNextStep();
        if (!blockNext) {
          this.step = s;
          this.emitStepper();
        }
      }
      if (s < this.step) {
        const blockPrev = this.getPreviusStep();
        if (!blockPrev) {
          this.step = s;
          this.emitStepper();
        }
      }
    }
  }

  stepPrecedente() {
    if (this.step > 0) {
      this.step = this.step - 1;
    }
    this.emitStepper();
  }

  stepSuccessivo() {
    if (this.step < this.option?.stepperLabel?.length && !this.getNextStep()) {
      this.step = this.step + 1;
    }
    this.emitStepper();
  }
  emitStepper() {
    this.handleStepper.emit(this.step);
  }


  getNextStep() {
    return this.option?.blockNext;
  }

  getPreviusStep() {
    return this.option?.blockPrevious;
  }

}
