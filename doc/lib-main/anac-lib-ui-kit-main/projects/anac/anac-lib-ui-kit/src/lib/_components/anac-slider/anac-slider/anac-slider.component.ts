import { Component, Input, Output, OnInit, EventEmitter } from '@angular/core';
import { Router } from '@angular/router';
import { UtilityService } from './../../../_services/utility.service';

@Component({
  selector: 'lib-anac-slider',
  templateUrl: './anac-slider.component.html',
  styleUrls: ['./anac-slider.component.scss']
})
export class AnacSliderComponent implements OnInit {

  @Input() id = this.utilityService.randomNumber();
  @Input() label?: string;
  @Input() ratingNumber = 5;
  @Output() selectedRating = new EventEmitter<any>();

  rating = 1;
  options = [];
  constructor(
    private utilityService: UtilityService,
    private router: Router
  ) { }

  ngOnInit(): void {
    for (let index = 1; index <= this.ratingNumber; index++) {
      this.options.push(index);
    }
  }

  getRating() {
    this.selectedRating.emit(this.rating);
  }
}
