import { FormsModule } from '@angular/forms';
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacToggleComponent } from './anac-toggle/anac-toggle.component';



@NgModule({
  declarations: [
    AnacToggleComponent
  ],
  imports: [
    CommonModule,
    FormsModule
  ],
  exports: [
    AnacToggleComponent
  ]
})
export class AnacToggleModule { }
