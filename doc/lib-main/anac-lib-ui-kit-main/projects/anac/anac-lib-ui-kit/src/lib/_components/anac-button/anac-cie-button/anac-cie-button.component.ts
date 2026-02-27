import { Component, EventEmitter, Input, Output } from '@angular/core';
import { Router } from '@angular/router';
import { UtilityService } from './../../../_services/utility.service';

@Component({
  selector: 'lib-anac-cie-button',
  templateUrl: './anac-cie-button.component.html',
  styleUrls: ['./anac-cie-button.component.scss']
})
export class AnacCieButtonComponent {

  @Input() id = this.utilityService.randomNumber();
  @Input() route?: string;
  @Input() testo: string;
  @Output() cieClick = new EventEmitter<any>();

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
    this.cieClick.emit(true);
  }

}
