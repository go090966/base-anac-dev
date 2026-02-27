import { Component, Input, Output, EventEmitter } from '@angular/core';
import { UtilityService } from './../../_services/utility.service';

@Component({
  selector: 'lib-anac-alert-wrapper',
  templateUrl: './alert-wrapper.component.html',
  styleUrls: ['./alert-wrapper.component.scss']
})
export class AlertWrapperComponent {

  @Input() type!: 'success' | 'warning' | 'info' | 'danger';
  @Input() title?: string;
  @Input() closable?: boolean;
  @Input() size?: 'sm' | 'md' | 'lg' | null;
  @Input() id = this.utilityService.randomNumber();
  @Output() handleClose = new EventEmitter<any>();

  constructor(
    private utilityService: UtilityService
  ) { }

  close () {
    this.handleClose.emit(true);
  }
}
