import { AnacPopoverInfoComponent } from './anac-popover-info/anac-popover-info.component';
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';



@NgModule({
  declarations: [
    AnacPopoverInfoComponent
  ],
  imports: [
    CommonModule,
    NgbModule
  ],
  exports: [
    AnacPopoverInfoComponent
  ],
  providers: [
  ]
})
export class AnacPopoverInfoModule { }
