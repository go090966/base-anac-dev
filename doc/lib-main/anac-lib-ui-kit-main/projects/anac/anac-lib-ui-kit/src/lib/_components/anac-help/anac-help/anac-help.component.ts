import { Component, Input } from '@angular/core';
import { UtilityService } from '../../../_services/utility.service';

@Component({
  selector: 'lib-anac-help',
  templateUrl: './anac-help.component.html',
  styleUrls: ['./anac-help.component.scss']
})
export class AnacHelpComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() route ?: string;

  constructor(
    private utilityService: UtilityService,
  ) { }

}
