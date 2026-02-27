import { UtilityService } from './../../../_services/utility.service';
import { PopoverInfoOptions } from './../model/popover-info-options';
import { Component, Input } from '@angular/core';

@Component({
  selector: 'lib-anac-popover-info',
  templateUrl: './anac-popover-info.component.html',
  styleUrls: ['./anac-popover-info.component.scss']
})
export class AnacPopoverInfoComponent {

  @Input() options?: PopoverInfoOptions;
  @Input() id = this.utilityService.randomNumber();

  constructor(
    private utilityService: UtilityService
  ) { }

}
