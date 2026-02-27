import { Component, Input } from '@angular/core';
import { AvatarOptions } from '../model/avatar-options';
import { UtilityService } from './../../../_services/utility.service';

@Component({
  selector: 'lib-anac-avatar',
  templateUrl: './anac-avatar.component.html',
  styleUrls: ['./anac-avatar.component.scss']
})
export class AnacAvatarComponent {

  @Input() options: AvatarOptions;
  @Input() label: string;
  @Input() id = this.utilityService.randomNumber();

  constructor(
    private utilityService: UtilityService
  ) {
    // avatar
  }

  nameAndSurname(): string {
    const completeName = this.label.split(' ');
    const name = completeName[0].charAt(0);
    const surname = completeName[1].charAt(0);
    return name + surname;
  }

}
