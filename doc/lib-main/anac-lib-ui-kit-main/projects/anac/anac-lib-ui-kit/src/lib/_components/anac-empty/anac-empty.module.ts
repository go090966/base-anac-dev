import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacEmptyRouteComponent } from './anac-empty-route/anac-empty-route.component';



@NgModule({
  declarations: [AnacEmptyRouteComponent],
  imports: [
    CommonModule
  ],
  exports: [AnacEmptyRouteComponent]
})
export class AnacEmptyModule { }
