import { Component, Input } from '@angular/core';
import { AnacCookieService } from '../services/anac-cookie.service';

@Component({
  selector: 'anac-app-cookie',
  templateUrl: './anac-cookie.component.html',
  styleUrls: ['./anac-cookie.component.scss']
})
export class CookieComponent {

  @Input() confirm = 'Conferma';

  constructor(public cookieService: AnacCookieService) { }

  accettaCookie() {
    this.cookieService.setCookie(true);
  }

}
