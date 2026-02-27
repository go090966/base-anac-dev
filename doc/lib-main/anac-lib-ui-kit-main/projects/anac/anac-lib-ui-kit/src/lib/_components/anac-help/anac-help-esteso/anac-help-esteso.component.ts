import { Component, Input, OnInit } from '@angular/core';
import { UtilityService } from '../../../_services/utility.service';

@Component({
  selector: 'lib-anac-help-esteso',
  templateUrl: './anac-help-esteso.component.html',
  styleUrls: ['./anac-help-esteso.component.scss']
})
export class AnacHelpEstesoComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() route?: string;

  constructor(
    private utilityService: UtilityService,
  ) { }


  routingHelp() {
    window.open(this.route, '_blank');
  }
}
