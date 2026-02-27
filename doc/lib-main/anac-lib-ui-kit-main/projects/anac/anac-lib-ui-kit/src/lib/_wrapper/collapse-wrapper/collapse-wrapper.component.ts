import { Component, Input } from '@angular/core';
import { UtilityService } from '../../_services/utility.service';

@Component({
  selector: 'lib-anac-collapse-wrapper',
  templateUrl: './collapse-wrapper.component.html',
  styleUrls: ['./collapse-wrapper.component.scss', '../../shared-styles/anac-styles.scss']
})
export class CollapseWrapperComponent {

  @Input() title;
  @Input() id = this.utilityService.randomNumber();
  @Input() close = false;
  constructor(
    private utilityService: UtilityService,
  ) { }

}
