import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacTabComponent } from './anac-tab/anac-tab.component';
import { AnacTabFieldsComponent } from './anac-tab-fields/anac-tab-fields.component';



@NgModule({
  declarations: [
    AnacTabComponent,
    AnacTabFieldsComponent
  ],
  imports: [
    CommonModule
  ],
  exports: [
    AnacTabComponent,
    AnacTabFieldsComponent
  ]
})
export class AnacTabModule { }
