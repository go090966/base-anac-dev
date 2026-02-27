import { Component, Input, OnInit} from '@angular/core';
import { Router } from '@angular/router';
import { DropdownOptions } from '../model/dropdown-options';
import { UtilityService } from './../../../_services/utility.service';

@Component({
  selector: 'lib-anac-dropdown',
  templateUrl: './anac-dropdown.component.html',
  styleUrls: ['./anac-dropdown.component.scss']
})
export class AnacDropdownComponent implements OnInit {

  @Input() option?: DropdownOptions;
  @Input() label?: string;
  @Input() id = this.utilityService.randomNumber();

  constructor(
    private utilityService: UtilityService,
    private router: Router
  ) { }

  ngOnInit(): void {
    if (!this.label) {
      this.label = 'Apri';
    }
  }

  async action(action?: any, route?: string) {
    if (route) {
      this.router.navigate([route]);
    }
    else if (action) {
      await action();
    }
  }
}
