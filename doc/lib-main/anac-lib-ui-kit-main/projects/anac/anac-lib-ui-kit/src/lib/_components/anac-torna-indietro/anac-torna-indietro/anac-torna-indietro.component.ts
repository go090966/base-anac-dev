import { Component, Input } from '@angular/core';
import { UtilityService } from '../../../_services/utility.service';
declare const bootstrap: any;

@Component({
  selector: 'lib-anac-torna-indietro',
  templateUrl: './anac-torna-indietro.component.html',
  styleUrls: ['./anac-torna-indietro.component.scss']
})
export class AnacTornaIndietroComponent {
  @Input() id = this.utilityService.randomNumber();
  @Input() btn?: boolean;
  @Input() testo?: string;

  constructor(
    private utilityService: UtilityService
  ) { }

  tornaIndietro() {
    const btnElement = document.getElementById(this.id);
    const history = new bootstrap.HistoryBack(btnElement);
    history?.back();
  }

}
