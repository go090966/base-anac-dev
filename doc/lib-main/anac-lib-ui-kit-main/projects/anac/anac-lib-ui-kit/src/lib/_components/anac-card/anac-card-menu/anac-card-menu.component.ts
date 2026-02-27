import { Component, Input } from '@angular/core';
import { UtilityService } from './../../../_services/utility.service';
import { AnacCardMenuOptions } from './../model/anac-card-menu-options';
import { Router } from '@angular/router';

@Component({
  selector: 'lib-anac-card-menu',
  templateUrl: './anac-card-menu.component.html',
  styleUrls: ['./anac-card-menu.component.scss'],
})
export class AnacCardMenuComponent {
  @Input() id = this.utilityService.randomNumber();
  @Input() option?: AnacCardMenuOptions;

  constructor(
    private utilityService: UtilityService,
    private router: Router,
  ) { }

  getGuidaRapidaURL(url: string) {
    if (url.includes('/it/') || url.includes('/en/')) {
      if (url.includes('/it/')) {
        url = url.replace('/it/', this.option?.language === 'en-EN' ? '/en/' : '/it/');
      }
      if (url.includes('/en/')) {
        url = url.replace('/en/', this.option?.language === 'en-EN' ? '/en/' : '/it/');
      }
    }
    return url;
  }

  routingServizio() {
    if (this.option.serviceLink) {
      this.router.navigate(['/' + this.option.serviceLink]);
    } else {
      window.open(this.option.servizioEsternoUrl, '_blank');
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
