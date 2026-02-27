import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacSidebarComponent } from './anac-sidebar/anac-sidebar.component';



@NgModule({
  declarations: [
    AnacSidebarComponent
  ],
  imports: [
    CommonModule
  ],
  exports: [
    AnacSidebarComponent
  ]
})
export class AnacSidebarModule { }
