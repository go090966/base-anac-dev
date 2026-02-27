
import { Component, Input } from '@angular/core';
import { UtilityService } from '../../_services/utility.service';

@Component({
  selector: 'lib-anac-collout-wrapper',
  templateUrl: './collout-wrapper.component.html',
  styleUrls: ['./collout-wrapper.component.scss', '../../shared-styles/anac-styles.scss']
})
export class ColloutWrapperComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() title;
  @Input() option?: 'success' | 'warning' | 'danger' | 'important' | 'note';

  constructor(
    private utilityService: UtilityService,
  ) { }


}
