import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacRaitingComponent } from './anac-raiting/anac-raiting.component';
import { FormsModule } from '@angular/forms';



@NgModule({
  declarations: [
    AnacRaitingComponent
  ],
  imports: [
    CommonModule,
    FormsModule
  ],
  exports: [
    AnacRaitingComponent
  ]
})
export class AnacRaitingModule { }
