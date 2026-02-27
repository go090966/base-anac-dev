import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacStepperComponent } from './anac-stepper/anac-stepper.component';
import { AnacButtonModule } from '../anac-button/anac-button.module';



@NgModule({
  declarations: [
    AnacStepperComponent
  ],
  imports: [
    CommonModule,
    AnacButtonModule,
  ],
  exports: [
    AnacStepperComponent
  ]
})
export class AnacStepperModule { }
