import { LocalizationService } from '@anacnpm/anac-lib-language';
import { formatDate } from '@angular/common';
import { Component, Input, OnInit } from '@angular/core';
import { UtilityService } from '../../../_services/utility.service';
import { AvvisoInformativoModel } from '../model/avviso-informativo.model';

@Component({
  selector: 'lib-anac-avviso-informativo',
  templateUrl: './anac-avviso-informativo.component.html',
  styleUrls: ['./anac-avviso-informativo.component.scss']
})
export class AnacAvvisoInformativoComponent implements OnInit {

  @Input() id = this.utilityService.randomNumber();
  @Input() avvisoInformativo?: AvvisoInformativoModel;
  @Input() titoloAlert?: string;

  dataI = '';
  close = false;
  lingua = this.localizationService.getLang();
  option = 'dd/MM/yyyy';

  constructor(
    private utilityService: UtilityService,
    private localizationService: LocalizationService,
  ) { }

  ngOnInit(): void {
    this.titoloAlert = this.titoloAlert ? this.titoloAlert : 'Avviso informativo';
  }

  handleClose(event) {
    this.close = event;
  }

  handleOpen() {
    this.close = false;
  }

  abilitaAvviso() {
    if (!this.avvisoInformativo) {
      return false;
    } else {
      if (this.avvisoInformativo?.disabilita) {
        return false;
      }
      try {
        const now = new Date();
        const dataI = this.avvisoInformativo?.dataInizio ? new Date(this.avvisoInformativo?.dataInizio) : now;
        // per visualizzarla
        this.dataI = formatDate(dataI, this.option, 'it-IT');
        const dataF = this.avvisoInformativo?.dataFine ? new Date(this.avvisoInformativo?.dataFine) : now;
        dataF.setHours(23, 59, 59);
        if ((dataI > dataF) || (now < dataI) || (now > dataF)) {
          return false;
        }
        return true;
      } catch (error) {
        console.error('Error Avviso Informativo: ', error);
        return false;
      }
    }
  }
}
