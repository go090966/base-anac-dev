import { LocalizationService } from '@anacnpm/anac-lib-language';
import { AnacLibToastService, ButtonSize, ThemeColor } from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { CONSTANTS } from 'src/app/_shared/constants';

@Component({
  selector: 'anac-ui-kit-ui-popover',
  templateUrl: './ui-popover.component.html',
  styleUrls: ['./ui-popover.component.scss'],
})
export class UiPopoverComponent implements OnInit {
  constructor(
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
    private localizationService: LocalizationService,
  ) { }

  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  codeTS = `
  // ui-popover.component.ts
`;
  codeHTML = `
  <!-- UI-POPOVER  ui-popover.component.html -->
  <div class="d-flex justify-content-center mt-5">
      <button type="button" class="btn btn-outline-primary me-2" placement="top"
          ngbPopover="Vivamus sagittis lacus vel augue laoreet rutrum faucibus." popoverTitle="Popover on top">
          Popover on top
      </button>
  </div>
  <div class="d-flex justify-content-center mt-5">
    <button type="button" class="btn btn-outline-primary me-2" ngbPopover="You see, I show up on hover!"
        triggers="mouseenter:mouseleave" popoverTitle="Pop title">
        Hover over me!
    </button>
  </div>
<!-- UI-POPOVER-->`;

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
