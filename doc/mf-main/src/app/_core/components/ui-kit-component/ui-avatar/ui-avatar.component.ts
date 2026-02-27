import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, AvatarOptions, ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-avatar',
  templateUrl: './ui-avatar.component.html',
  styleUrls: ['./ui-avatar.component.scss'],
})
export class UiAvatarComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  aOptions = new AvatarOptions();
  aOptions2 = new AvatarOptions();
  aOptions3 = new AvatarOptions();
  aOptions4 = new AvatarOptions();
  aOptions5 = new AvatarOptions();
  codePage = '';

  codeTS = `

  // ui-avatar.component.ts

  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  aOptions = new AvatarOptions();
  aOptions2 = new AvatarOptions();
  aOptions3 = new AvatarOptions();
  aOptions4 = new AvatarOptions();
  aOptions5 = new AvatarOptions();

  constructor() {
    this.aOptions2.color = 'secondary';
    this.aOptions2.size = 'xl';
    this.aOptions2.profileImage = 'https://randomuser.me/api/portraits/men/46.jpg';
    this.aOptions2.extraText = 'Dipendente DXC';
    this.aOptions4.color = 'secondary';
    this.aOptions4.size = 'md';
    this.aOptions4.nameAndSurnamePic = true;
    this.aOptions5.nameAndSurnamePic = true;
    this.aOptions5.extraText = 'Dipendente DXC';
    this.aOptions5.color = 'primary';
    this.aOptions5.size = 'xxl';
   }

  `;
  codeHTML = `

    <!-- UI-AVATAR  ui-avatar.component.html -->
  <div class="displayAvatar d-flex justify-content-center">
        <div>
            <lib-anac-avatar></lib-anac-avatar>
        </div>
    </div>
    <div class="displayAvatar d-flex justify-content-center">
        <div class="mt-5">
            <lib-anac-avatar [options]="aOptions" [label]="'William Franciosi'"></lib-anac-avatar>
        </div>
    </div>
    <div class="displayAvatar d-flex justify-content-center">
        <div class="mt-5">
            <lib-anac-avatar [options]="aOptions2" [label]="'Vito Buonsanto'"></lib-anac-avatar>
        </div>
    </div>
    <div class="displayAvatar d-flex justify-content-center">
        <div class="mt-5">
            <lib-anac-avatar [options]="aOptions4" [label]="'Lorenzo Cucuzzella'"></lib-anac-avatar>
        </div>
    </div>
    <div class="displayAvatar d-flex justify-content-center">
        <div class="mt-5">
            <lib-anac-avatar [options]="aOptions5" [label]="'Matteo Raiola'"></lib-anac-avatar>
        </div>
    </div>
    <!-- UI-AVATAR-->
    `;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  constructor(
    private activateRoute: ActivatedRoute,
    private localizationService: LocalizationService,
    private toasterService: AnacLibToastService,
  ) {
    this.aOptions2.color = 'secondary';
    this.aOptions2.size = 'xl';
    this.aOptions2.profileImage =
      'https://randomuser.me/api/portraits/men/46.jpg';
    this.aOptions2.extraText = this.localizationService.translate('Dipendente DXC');
    this.aOptions4.color = 'secondary';
    this.aOptions4.size = 'md';
    this.aOptions4.nameAndSurnamePic = true;
    this.aOptions5.nameAndSurnamePic = true;
    this.aOptions5.extraText = this.localizationService.translate('Dipendente DXC');
    this.aOptions5.color = 'primary';
    this.aOptions5.size = 'xxl';
  }

  ngOnInit(): void {
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  selezionaSezione(sezione: 'descrizione' | 'ts' | 'html') {
    this.currentMode = sezione;
  }
  copyToClipboard(text: string) {
    try {

      const textarea = document.createElement('textarea');
      textarea.value = text;
      textarea.setAttribute('readonly', '');
      textarea.style.position = 'absolute';
      textarea.style.left = '-9999px';
      document.body.appendChild(textarea);
      textarea.select();
      document.execCommand('copy');
      document.body.removeChild(textarea);
      this.toasterService.okToast(this.localizationService.translate('copiaSuccesso')
      );
    } catch (error) {
      this.toasterService.alertToast(this.localizationService.translate('copiaErrore'));

    }
  }
}
