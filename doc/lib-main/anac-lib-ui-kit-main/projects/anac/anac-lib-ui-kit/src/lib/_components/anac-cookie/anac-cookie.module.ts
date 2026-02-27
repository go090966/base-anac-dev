import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CookieComponent } from './anac-cookie/anac-cookie.component';



@NgModule({
  declarations: [
    CookieComponent
  ],
  imports: [
    CommonModule
  ],
  exports: [
    CookieComponent
  ]
})
export class AnacCookieModule { }
