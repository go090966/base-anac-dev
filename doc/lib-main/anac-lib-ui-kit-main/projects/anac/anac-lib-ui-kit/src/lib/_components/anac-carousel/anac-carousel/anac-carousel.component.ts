import { AfterViewInit, Component, HostListener, Input } from '@angular/core';
import { UtilityService } from '../../../_services/utility.service';

import Swiper from '../js/swiper.min.js';
import { CarouselElement } from '../model/carousel-element.js';
import * as configurationProp from '../model/configuration';
@Component({
  selector: 'lib-anac-carousel',
  templateUrl: './anac-carousel.component.html',
  styleUrls: ['./anac-carousel.component.scss', '../../../shared-styles/anac-styles.scss']
})
export class AnacCarouselComponent implements AfterViewInit {

  @Input() id = this.utilityService.randomNumber();
  @Input() title?: string;
  @Input() elements!: Array<CarouselElement>;
  @Input() arrow?: boolean;
  @Input() readAll?: string;
  @Input() readAllLabel?: string;
  mySwiper: any;

  constructor(private utilityService: UtilityService) {
  }
  ngAfterViewInit(): void {
    this.initializeCarousel(configurationProp.getConfiguration());
  }

  @HostListener('window:resize', ['$event'])
  onResize(event?) {
    setTimeout(() => this.initializeCarousel(configurationProp.getConfiguration()), 500);
  }

  initializeCarousel(options) {
    this.mySwiper = new Swiper('.swiper-container', options);
  }



}
