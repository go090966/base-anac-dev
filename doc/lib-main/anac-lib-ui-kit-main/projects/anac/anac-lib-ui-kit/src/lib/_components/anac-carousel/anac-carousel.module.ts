import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnacCarouselComponent } from './anac-carousel/anac-carousel.component';
import { AnacCardModule } from '../anac-card/anac-card.module';
import { RouterModule } from '@angular/router';


@NgModule({
  declarations: [
    AnacCarouselComponent
  ],
  imports: [
    CommonModule,
    AnacCardModule,
    RouterModule
  ],
  exports: [
    AnacCarouselComponent,
  ]
})
export class AnacCarouselModule { }
