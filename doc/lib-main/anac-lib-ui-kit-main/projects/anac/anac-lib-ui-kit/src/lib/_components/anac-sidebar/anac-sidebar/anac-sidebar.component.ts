import { Component, Input } from '@angular/core';
import { Router } from '@angular/router';
import { UtilityService } from '../../../_services/utility.service';
import { AnacOptionSidebar } from '../model/anac-option-sedebar';

@Component({
  selector: 'lib-anac-sidebar',
  templateUrl: './anac-sidebar.component.html',
  styleUrls: ['./anac-sidebar.component.scss'],
})
export class AnacSidebarComponent {
  @Input() id = this.utilityService.randomNumber();
  @Input() titolo?: string;
  @Input() option?: AnacOptionSidebar;
  constructor(private utilityService: UtilityService, public router: Router) { }

  goto(obj: any) {
    if (obj?.queryParam) {
      this.router.navigate([obj?.routerLink], { queryParams: obj?.queryParam });
    } else {
      this.router.navigate([obj?.routerLink]);
    }
  }

  getActiveLink(obj) {
    const param = this.router.url.split('?');
    return this.checkSideBarQueryParam(obj, param);
  }

  checkSideBarQueryParam(obj, param) {
    try {
      const url = param[0];
      const verificaUrl = this.router.url.split('?')[0] === url;
      // verifica query param
      const queryParam = param[1];
      if (!queryParam && !obj?.queryParam) {
        return this.router.url === obj?.routerLink;
      }
      if (queryParam && !obj?.queryParam) {
        return this.router.url.split('?')[0] === obj?.routerLink;
      }
      const multiParam = queryParam?.split('&');
      let validParam = true;
      if (multiParam && multiParam?.length) {
        multiParam.forEach((p) => {
          const par = p.split('=');
          const queryP = par[0]?.toString();
          const res = obj?.queryParam[queryP] === par[1];
          if (res) {
            return validParam && verificaUrl;
          }
          validParam = res;
        });
      }
      return validParam && verificaUrl;
    } catch (error) {
      console.log('error sidebar: ', error);
    }
  }

  checkExpanded(id) {
    let returnExp = true;
    try {
      const ret = $('#idCollapse' + id + this.id ).attr('aria-expanded');
      returnExp = ret === 'true';
    } catch (error) {
      console.log('error expand #idCollapse' + id + this.id);
    }
    return returnExp;
  }

  isActive(opt) {
    let active = false;
    if (opt && opt?.fields?.length) {
      opt.fields.forEach((e) => {
        if (this.router.url.split('?')[0] === e.routerLink) {
          active = true;
        }
      });
    }
    return active;
  }
}
