import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { UtilityService } from '../../../_services/utility.service';
import { AnacOptionPagination } from '../../anac-pagination/model/anac-option-pagination';
import { AnacOptionTable } from '../model/table-option';
import { AnacOrdinamentoService } from '../services/anac-ordinamento.service';
import { LocalizationService } from '@anacnpm/anac-lib-language';


@Component({
  selector: 'lib-anac-table',
  templateUrl: './anac-table.component.html',
  styleUrls: ['./anac-table.component.scss'],
  providers: [AnacOrdinamentoService]
})
export class AnacTableComponent implements OnInit {

  @Input() id = this.utilityService.randomNumber();
  @Input() optionPagination = new AnacOptionPagination();
  @Input() option = new AnacOptionTable();
  @Output() pageChange = new EventEmitter<AnacOptionPagination>();
  @Output() orderChange = new EventEmitter<{ id: string, label: string; order: '' | 'asc' | 'desc' | null }>();
  constructor(
    private utilityService: UtilityService,
    private anacOrdinamentoService: AnacOrdinamentoService,
    private localizationService: LocalizationService,
  ) { }

  ngOnInit(): void {
    this.anacOrdinamentoService.setOrderInit(this.option?.labelColumns);
  }

  handlePagination(event) {
    this.pageChange.emit(event);
  }

  getActionLabel() {
    return this.localizationService.translate('azioni');
  }


  getFieldType(val, type?: 'string' | 'number' | 'currency' | 'date') {
    if (!type) {
      return val;
    }
    switch (type) {
      case 'string':
      case 'number':
      case 'number':
      case 'currency':
      case 'date':
      default:
        return val;
    }
  }

  async action(actions) {
    if (actions) {
      await actions();
    }
  }

  getIstanceOfString(th) {
    return (typeof th === 'string');
  }

  orderTable(th) {
    this.anacOrdinamentoService.setOrder(th);
    this.orderChange.emit({ id: th?.id, label: th?.label, order: this.anacOrdinamentoService.getOrder(th) });
  }

  getOrder(th) {
    return this.anacOrdinamentoService.getOrder(th);
  }
}
