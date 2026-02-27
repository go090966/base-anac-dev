import { Component, EventEmitter, Input, OnInit, Output } from '@angular/core';
import { Router } from '@angular/router';
import { ChipOptions } from '../model/chip-options';
import { UtilityService } from './../../../_services/utility.service';


@Component({
  selector: 'lib-anac-chip',
  templateUrl: './anac-chip.component.html',
  styleUrls: ['./anac-chip.component.scss']
})
export class AnacChipComponent implements OnInit {

  @Input() option?: ChipOptions;
  @Input() label?: string;
  @Input() id = this.utilityService.randomNumber();
  @Output() deleteChip = new EventEmitter<any>();

  constructor(
    private utilityService: UtilityService,
    private router: Router
  ) { }

  ngOnInit(): void {
    if (!this.label) {
      this.label = 'Label';
    }
  }

  deleteChipFilter() {
    this.deleteChip.emit({
      id: this.id, label: this.label, close: true
    });
  }

}
