import { FormsModule } from '@angular/forms';
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacSliderComponent } from './anac-slider/anac-slider.component';



@NgModule({
  declarations: [
    AnacSliderComponent
  ],
  imports: [
    CommonModule,
    FormsModule
  ],
  exports: [
    AnacSliderComponent
  ]
})
export class AnacSliderModule { }
