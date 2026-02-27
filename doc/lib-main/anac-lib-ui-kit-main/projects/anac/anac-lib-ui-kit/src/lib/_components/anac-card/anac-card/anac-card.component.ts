import { Component, Input } from '@angular/core';
import { Router } from '@angular/router';
import { AnacCardOptions } from '../model/anac-card-options';
import { UtilityService } from './../../../_services/utility.service';


@Component({
  selector: 'lib-anac-card',
  templateUrl: './anac-card.component.html',
  styleUrls: ['./anac-card.component.scss']
})
export class AnacCardComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() title?: string;
  @Input() option?: AnacCardOptions;


  constructor(
    private utilityService: UtilityService,
    private router: Router
  ) { }

  async action(action?: any, route?: string) {
    if (route) {
      this.router.navigate([route]);
    }
    else if (action) {
      await action();
    }
  }

  truncate(str: any, n?: number) {
    if (!n) {
      n = 70;
    }
    if (str) {
      return (str.length > n) ? str.slice(0, n - 1) + '...' : str;
    }
    return '';
  }
}
