import { Injectable } from '@angular/core';
import { Router } from '@angular/router';

@Injectable({
  providedIn: 'root'
})
export class AnacHelpService {
  previusRoute = '';
  constructor(
    public router: Router,
  ) { }

  goTo(route: any) {
    window.open(route, '_blank');
  }

  gotoPreviusRoute() {
    if (this.previusRoute) {
      this.router.navigate([this.previusRoute]);
    }
  }
}
