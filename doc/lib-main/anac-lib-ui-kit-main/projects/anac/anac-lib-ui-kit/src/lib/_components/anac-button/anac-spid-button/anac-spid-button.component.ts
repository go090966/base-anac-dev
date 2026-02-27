import { Component, EventEmitter, Input, Output } from '@angular/core';
import { Router } from '@angular/router';
import { UtilityService } from './../../../_services/utility.service';

@Component({
  selector: 'lib-anac-spid-button',
  templateUrl: './anac-spid-button.component.html',
  styleUrls: ['./anac-spid-button.component.scss']
})
export class AnacSpidButtonComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() route?: string;
  @Input() testo: string;
  @Output() spidClick = new EventEmitter<any>();

  constructor(
    private router: Router,
    private utilityService: UtilityService
  ) { }

  goToLogin(route: string) {
    if (route) {
      this.router.navigate([route]);
    }
  }

  getClick() {
    this.spidClick.emit(true);
  }

}
