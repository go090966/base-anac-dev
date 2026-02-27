import { Component, Input, OnInit } from '@angular/core';
import { UtilityService } from '../../_services/utility.service';

@Component({
  selector: 'lib-accordion-wrapper',
  templateUrl: './accordion-wrapper.component.html',
  styleUrls: ['./accordion-wrapper.component.scss', '../../shared-styles/anac-styles.scss']
})
export class AccordionWrapperComponent {

  @Input() id = this.utilityService.randomNumber();

  constructor(
    private utilityService: UtilityService
  ) {
    
   }

}
