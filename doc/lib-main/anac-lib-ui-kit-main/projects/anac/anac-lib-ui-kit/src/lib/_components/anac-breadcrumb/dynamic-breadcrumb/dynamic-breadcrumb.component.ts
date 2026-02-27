import { Component, Input, OnInit } from '@angular/core';
import { ActivatedRoute, Event, NavigationEnd, Router } from '@angular/router';
import { IBreadCrumb } from '../model/breadcrumb.interface';
import { distinctUntilChanged, filter } from 'rxjs/operators';
import { UtilityService } from '../../../_services/utility.service';

@Component({
  selector: 'lib-anac-breadcrumb',
  templateUrl: './dynamic-breadcrumb.component.html',
  styleUrls: ['./dynamic-breadcrumb.component.scss']
})
export class DynamicBreadcrumbComponent implements OnInit {
  @Input() id = this.utilityService.randomNumber();
  public breadcrumbs: IBreadCrumb[];

  constructor(
    private router: Router,
    private activatedRoute: ActivatedRoute,
    private utilityService: UtilityService
  ) {
    this.breadcrumbs = this.buildBreadCrumb(this.activatedRoute.root);
  }

  ngOnInit() {
    this.router.events.pipe(
      filter((event: Event) => event instanceof NavigationEnd),
      distinctUntilChanged(),
    ).subscribe(() => {
      this.breadcrumbs = this.buildBreadCrumb(this.activatedRoute.root);
    });
  }

  goHome() {
    this.router.navigate(['/home']);
  }

  goBack() {
    if (this.breadcrumbs?.length) {
      if (this.breadcrumbs?.length === 1) {
        this.router.navigate(['/home']);
      }
      const pathArray = [...this.breadcrumbs];
      const path = pathArray.reverse();
      const pathRev = path[1];
      this.router.navigate([pathRev.url]);
      return;
    }


    if (!this.activatedRoute.parent || this.activatedRoute.parent === null) {

      this.goHome();

    } else {
      this.router.navigate(['../'], { relativeTo: this.activatedRoute });
    }

  }

  // metodo per verificare se la posizione attuale è sulla home o meno
  checkInHome() {
    if (window.location.pathname === '/home' || window.location.pathname === '/' || this.breadcrumbs?.length < 1) {
      return false;
    } else {
      return true;
    }
  }

  buildBreadCrumb(route: ActivatedRoute, url: string = '', breadcrumbs: IBreadCrumb[] = []): IBreadCrumb[] {
    // If no routeConfig is available we are on the root path
    const label = route.routeConfig && route.routeConfig.data ? route.routeConfig.data.breadcrumb : '';
    let path = route.routeConfig && route.routeConfig.data ? route.routeConfig.path : '';
    const queryParam = route.snapshot.params;

    try {
      for (const key in queryParam) {
        if (queryParam.hasOwnProperty(key)) {
          // Costruisce il pattern regex per cercare le occorrenze della chiave preceduta da ":"
          const regex = new RegExp(`:${key}`, 'g');
          // Sostituisce le occorrenze trovate con il valore corrispondente dall'oggetto JSON
          path = path.replace(regex, queryParam[key]);
        }
      }
    } catch (error) {
      console.error(error);
    }
    // In the routeConfig the complete path is not available,
    // so we rebuild it each time
    const nextUrl = path ? `${url}/${path}` : url;

    const breadcrumb: IBreadCrumb = {
      label,
      url: nextUrl
    };
    // Only adding route with non-empty label
    const newBreadcrumbs = breadcrumb.label ? [...breadcrumbs, breadcrumb] : [...breadcrumbs];
    if (route.firstChild) {
      // If we are not on our current path yet,
      // there will be more children to look after, to build our breadcumb
      return this.buildBreadCrumb(route.firstChild, nextUrl, newBreadcrumbs);
    }
    return newBreadcrumbs;
  }

  routerLink(breadcrumb, i) {

    if (this.breadcrumbs?.length <= 1) {
      return;
    }

    if (this.breadcrumbs?.length - 1 === i) {
      return;
    }

    const url = [];
    const copyURL = [];

    if (this.breadcrumbs?.length && this.breadcrumbs[i] && this.breadcrumbs[i]?.url) {
      this.router.navigate([this.breadcrumbs[i]?.url]);
    } else {
      this.breadcrumbs.forEach(element => {
        copyURL.push(element.url);
      });
      const copyPath = [...copyURL];
      const indexOfGoto = this.breadcrumbs.indexOf(breadcrumb);

      for (let index = 0; index <= indexOfGoto; index++) {
        url.push(copyPath[index]);
      }

      const goTo = url.toString().split(',').join('');
      this.router.navigate([goTo]);
    }


  }
}

