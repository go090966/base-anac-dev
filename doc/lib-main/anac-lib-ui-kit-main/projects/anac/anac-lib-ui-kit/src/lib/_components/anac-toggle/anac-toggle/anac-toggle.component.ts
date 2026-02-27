import { Component, EventEmitter, Input, Output } from '@angular/core';
import { UtilityService } from './../../../_services/utility.service';

@Component({
  selector: 'lib-anac-toggle',
  templateUrl: './anac-toggle.component.html',
  styleUrls: ['./anac-toggle.component.scss']
})
export class AnacToggleComponent {

  @Input() label?: string;
  @Input() id = this.utilityService.randomNumber();
  @Output() emittedValue = new EventEmitter<any>();
  value = null;

  constructor(
    private utilityService: UtilityService
  ) { }


  getValue(event: any) {
    this.emittedValue.emit(this.value);
  }

}
