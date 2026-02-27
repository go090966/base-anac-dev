import { FormsModule } from '@angular/forms';
import { AnacButtonComponent } from './anac-button/anac-button.component';
import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacSpidButtonComponent } from './anac-spid-button/anac-spid-button.component';
import { AnacCnsButtonComponent } from './anac-cns-button/anac-cns-button.component';
import { AnacCieButtonComponent } from './anac-cie-button/anac-cie-button.component';



@NgModule({
  declarations: [
    AnacButtonComponent,
    AnacSpidButtonComponent,
    AnacCnsButtonComponent,
    AnacCieButtonComponent
  ],
  imports: [
    CommonModule,
    FormsModule
  ],
  exports: [
    AnacButtonComponent,
    AnacSpidButtonComponent,
    AnacCnsButtonComponent,
    AnacCieButtonComponent
  ]
})
export class AnacButtonModule { }
