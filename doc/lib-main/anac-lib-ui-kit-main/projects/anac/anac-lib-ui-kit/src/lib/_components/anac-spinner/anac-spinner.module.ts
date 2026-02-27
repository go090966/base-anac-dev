import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacLoaderComponent } from './loader/anac-loader.component';
import { NgbModule } from '@ng-bootstrap/ng-bootstrap';



@NgModule({
  declarations: [
    AnacLoaderComponent
  ],
  imports: [
    CommonModule,
    NgbModule,
  ],
  exports: [
    AnacLoaderComponent
  ]
})
export class AnacSpinnerModule { }
