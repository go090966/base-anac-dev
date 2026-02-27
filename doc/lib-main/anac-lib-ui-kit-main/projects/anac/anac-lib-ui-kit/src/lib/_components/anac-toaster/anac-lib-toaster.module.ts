import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';
import { AnacLibToastsComponent } from './anac-toasts/anac-lib-toasts.component';



@NgModule({
  declarations: [AnacLibToastsComponent],
  imports: [
    CommonModule,
    NgbModule
  ],
  exports: [
    AnacLibToastsComponent
  ]
})
export class AnacLibToasterModule { }
