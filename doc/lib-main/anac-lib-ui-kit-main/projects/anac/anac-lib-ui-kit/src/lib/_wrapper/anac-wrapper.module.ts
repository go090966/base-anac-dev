import { ColloutWrapperComponent } from './collout-wrapper/collout-wrapper.component';
import { CollapseWrapperComponent } from './collapse-wrapper/collapse-wrapper.component';
import { AlertWrapperComponent } from './alert-wrapper/alert-wrapper.component';
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AccordionWrapperComponent } from './accordion-wrapper/accordion-wrapper.component';



@NgModule({
  declarations: [
    AlertWrapperComponent,
    CollapseWrapperComponent,
    ColloutWrapperComponent,
    AccordionWrapperComponent
  ],
  imports: [
    CommonModule
  ],
  exports: [
    AlertWrapperComponent,
    CollapseWrapperComponent,
    ColloutWrapperComponent,
    AccordionWrapperComponent
  ]
})
export class AnacWrapperModule { }
