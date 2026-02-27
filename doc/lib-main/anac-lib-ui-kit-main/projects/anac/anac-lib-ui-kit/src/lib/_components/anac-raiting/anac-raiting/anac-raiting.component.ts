import { Component, EventEmitter, Input, Output } from '@angular/core';
import { UtilityService } from './../../../_services/utility.service';

@Component({
  selector: 'lib-anac-raiting',
  templateUrl: './anac-raiting.component.html',
  styleUrls: ['./anac-raiting.component.scss']
})
export class AnacRaitingComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() label?: string;
  @Output() selectedRating = new EventEmitter<any>();
  raiting = null;

  constructor(
    private utilityService: UtilityService,
  ) { }

  getRating(event: any) {
    this.selectedRating.emit(this.raiting);
  }

}
