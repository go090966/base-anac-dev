import { Component, EventEmitter, Input, Output } from '@angular/core';
import { Router } from '@angular/router';
import { UtilityService } from './../../../_services/utility.service';

@Component({
  selector: 'lib-anac-cns-button',
  templateUrl: './anac-cns-button.component.html',
  styleUrls: ['./anac-cns-button.component.scss']
})
export class AnacCnsButtonComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() route?: string;
  @Input() testo: string;
  @Output() cnsClick = new EventEmitter<any>();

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
    this.cnsClick.emit(true);
  }

}
