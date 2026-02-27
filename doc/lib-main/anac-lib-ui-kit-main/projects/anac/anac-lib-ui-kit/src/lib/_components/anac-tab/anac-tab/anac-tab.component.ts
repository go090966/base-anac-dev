import { UtilityService } from './../../../_services/utility.service';

import { Component, Input } from '@angular/core';
import { TabOptions } from './../model/tab-options';

@Component({
  selector: 'lib-anac-tab',
  templateUrl: './anac-tab.component.html',
  styleUrls: ['./anac-tab.component.scss']
})
export class AnacTabComponent {

  @Input() options?: TabOptions;
  @Input() id = this.utilityService.randomNumber();

  constructor(
    private utilityService: UtilityService,
  ) { }
  innerWidth: any;
  mobileWidth = 991;
  
  ngOnInit() {
    this.innerWidth = window.innerWidth <= this.mobileWidth;
  }
  async action(functionBtn?: any) {
    if (functionBtn) {
      await functionBtn();
    }
  }
}
