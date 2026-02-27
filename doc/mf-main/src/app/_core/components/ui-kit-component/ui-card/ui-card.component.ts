import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacCardOptions,
  ButtonSize,
  FooterTag,
  ModalAnacService,
  ThemeColor,
  THEME_COLORS_ENUM,
  UI_LABELS_ANAC,
  AnacLibToastService
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { NGXLogger } from 'ngx-logger';
import { CONSTANTS } from 'src/app/_shared/constants';
import { assetUrl } from 'src/single-spa/asset-url';

@Component({
  selector: 'anac-ui-kit-ui-card',
  templateUrl: './ui-card.component.html',
  styleUrls: ['./ui-card.component.scss'],
})
export class UiCardComponent implements OnInit {
  pathHome = CONSTANTS.PATH_HOME;
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  codePage = '';
  codeTS = `
  // ui-card.component.ts

  pathHome = CONSTANTS.PATH_HOME;
  themeColor = ThemeColor;
  buttonSize = ButtonSize;

  body = '<strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has been the industry\'s standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting,  remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing <em>Lorem Ipsum</em> passages, and more recently with desktop publishing software like Aldus PageMaker including versions of <em>Lorem Ipsum</em>.';

  option = new AnacCardOptions();
  optionTag1 = new AnacCardOptions();
  optionTag2 = new AnacCardOptions();
  optionTag3 = new AnacCardOptions();

  constructor(private genericModalService: ModalAnacService) {
    const funzione = async (): Promise<void> => {
      this.openModalCustom();
    };
    this.option.functionCard = funzione;
    this.option.infoRoute = '/' + this.pathHome;
    this.option.background = 'secondary';
    this.option.date = '19/07/2022';
    this.option.category = '';
    this.option.signature = 'DXC';
    this.option.tag = 'Tag';
    this.option.iconLink = assetUrl('img/iconLink.svg');
    this.option.iconName = 'Landscape';

    const optionTag = new FooterTag();
    optionTag.tagName = 'Contratti pubblici';
    optionTag.tagType = 'CP';

    const optionTag1 = new FooterTag();
    optionTag1.tagName = 'Anticorruzione';
    optionTag1.tagType = 'AC';

    const optionTag2 = new FooterTag();
    optionTag2.tagName = 'Trasparenza';
    optionTag2.tagType = 'TS';


    const optionTas = [optionTag, optionTag1, optionTag2] as any;
    this.optionTag1.footerTag = optionTas;
    this.optionTag1.functionCard = funzione;
    this.optionTag1.infoRoute = '/' + this.pathHome;
    this.optionTag1.background = 'secondary';
    this.optionTag1.date = '19/07/2022';
    this.optionTag1.tag = 'Tag';
    this.optionTag1.iconLink = assetUrl('img/iconLink.svg');
    this.optionTag1.iconName = 'Landscape';
    this.optionTag1.readMoreLabel = localizationService.translate('readMoreLabel');



    const optionTas2 = [optionTag1, optionTag2] as any;
    this.optionTag2.footerTag = optionTas2;

    this.optionTag2.functionCard = funzione;
    this.optionTag2.infoRoute = '/' + this.pathHome;
    this.optionTag2.background = 'secondary';
    this.optionTag2.date = '20/07/2022';
    this.optionTag2.tag = 'Tag';
    this.optionTag2.iconLink = assetUrl('img/iconLink.svg');
    this.optionTag2.iconName = 'Landscape';
    this.optionTag2.readMoreLabel = localizationService.translate('readMoreLabel');


    const optionTagKit = new FooterTag();
    optionTagKit.tagName = 'Kit';
    optionTagKit.tagType = 'KIT';

    const optionTagGeneric = new FooterTag();
    optionTagGeneric.tagName = 'Generic';

    const optionTas3 = [optionTagKit, optionTagGeneric] as any;
    this.optionTag3.footerTag = optionTas3;
    this.optionTag3.functionCard = funzione;
    this.optionTag3.infoRoute = '/' + this.pathHome;
    this.optionTag3.background = 'secondary';
    this.optionTag3.date = '21/07/2022';
    this.optionTag3.tag = 'Tag';
    this.optionTag3.iconLink = assetUrl('img/iconLink.svg');
    this.optionTag3.iconName = 'Landscape';
    this.optionTag3.readMoreLabel = localizationService.translate('readMoreLabel');

  }

  openModalCustom() {
    const customBtn = [];
    const btn = {
      label: UI_LABELS_ANAC.CHIUDI,
      route: null,
      style: THEME_COLORS_ENUM.CUSTOM_TRANSPARENT,
      functionBtn: null,
    };
    customBtn.push(btn);
    this.genericModalService.openModalGenerico('Leggi di piu\'', this.body, customBtn);
  }

  `;
  codeHTML = `
  <!-- UI-CARD  ui-card.component.html -->

  <div class="row d-flex justify-content-center">
    <div>
        <lib-anac-card [title]="'Lorem Ipsum'">
            <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has
            been the industry's
            standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to
            make
            a type specimen book. It has survived not only five centuries, but also the leap into electronic
            typesetting,
            remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets
            containing
            <em>Lorem Ipsum</em> passages, and more recently with desktop publishing software like Aldus PageMaker
            including versions
            of <em>Lorem Ipsum</em>.
        </lib-anac-card>
    </div>
    <div class="mt-3">
        <lib-anac-card [option]="option">
            <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has
            been the industry's
            standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to
            make
            a type specimen book. It has survived not only five centuries, but also the leap into electronic
            typesetting,
            remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets
            containing
            <em>Lorem Ipsum</em> passages, and more recently with desktop publishing software like Aldus PageMaker
            including versions
            of <em>Lorem Ipsum</em>.
        </lib-anac-card>
    </div>
    <div class="mt-3">
        <div class="row">
            <div class="col-12 col-lg-6">
                <lib-anac-card [option]="optionTag1">
                    <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has
                    been the industry's
                    standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to
                    make
                    a type specimen book. It has survived not only five centuries, but also the leap into electronic
                    typesetting,
                    remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets
                    containing
                    <em>Lorem Ipsum</em> passages, and more recently with desktop publishing software like Aldus PageMaker
                    including versions
                    of <em>Lorem Ipsum</em>.
                </lib-anac-card>
            </div>
            <div class="col-12 col-lg-6">
                <lib-anac-card [option]="optionTag2">
                    <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has
                    been the industry's
                    standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to
                    make
                    a type specimen book. It has survived not only five centuries, but also the leap into electronic
                    typesetting,
                    remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets
                    containing
                    <em>Lorem Ipsum</em> passages, and more recently with desktop publishing software like Aldus PageMaker
                    including versions
                    of <em>Lorem Ipsum</em>.
                </lib-anac-card>
            </div>
            <div class="col-12 col-lg-6">
                <lib-anac-card [option]="optionTag3">
                    <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has
                    been the industry's
                    standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to
                    make
                    a type specimen book. It has survived not only five centuries, but also the leap into electronic
                    typesetting,
                    remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets
                    containing
                    <em>Lorem Ipsum</em> passages, and more recently with desktop publishing software like Aldus PageMaker
                    including versions
                    of <em>Lorem Ipsum</em>.
                </lib-anac-card>
            </div>
        </div>

    </div>
</div>

<!-- UI-CARD -->`;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  body =
    '<strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has been the industry\'s standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting,  remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing <em>Lorem Ipsum</em> passages, and more recently with desktop publishing software like Aldus PageMaker including versions of <em>Lorem Ipsum</em>.';

  option = new AnacCardOptions();
  optionTag1 = new AnacCardOptions();
  optionTag2 = new AnacCardOptions();
  optionTag3 = new AnacCardOptions();

  constructor(
    private genericModalService: ModalAnacService,
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) {
    const funzione = async (): Promise<void> => {
      this.openModalCustom();
    };
    this.option.functionCard = funzione;
    this.option.infoRoute = '/' + this.pathHome;
    this.option.background = 'secondary';
    this.option.date = '19/07/2022';
    this.option.category = '';
    this.option.signature = 'DXC';
    this.option.tag = 'Tag';
    this.option.iconLink = assetUrl('img/iconLink.svg');
    this.option.iconName = 'Landscape';
    this.option.readMoreLabel = localizationService.translate('readMoreLabel');

    const optionTag = new FooterTag();
    optionTag.tagName = 'Contratti pubblici';
    optionTag.tagType = 'CP';

    const optionTag1 = new FooterTag();
    optionTag1.tagName = 'Anticorruzione';
    optionTag1.tagType = 'AC';

    const optionTag2 = new FooterTag();
    optionTag2.tagName = 'Trasparenza';
    optionTag2.tagType = 'TS';

    const optionTas = [optionTag, optionTag1, optionTag2] as any;
    this.optionTag1.footerTag = optionTas;
    this.optionTag1.functionCard = funzione;
    this.optionTag1.infoRoute = '/' + this.pathHome;
    this.optionTag1.background = 'secondary';
    this.optionTag1.date = '19/07/2022';
    this.optionTag1.tag = 'Tag';
    this.optionTag1.iconLink = assetUrl('img/iconLink.svg');
    this.optionTag1.iconName = 'Landscape';
    this.optionTag1.readMoreLabel =
      localizationService.translate('readMoreLabel');

    const optionTas2 = [optionTag1, optionTag2] as any;
    this.optionTag2.footerTag = optionTas2;

    this.optionTag2.functionCard = funzione;
    this.optionTag2.infoRoute = '/' + this.pathHome;
    this.optionTag2.background = 'secondary';
    this.optionTag2.date = '20/07/2022';
    this.optionTag2.tag = 'Tag';
    this.optionTag2.iconLink = assetUrl('img/iconLink.svg');
    this.optionTag2.iconName = 'Landscape';
    this.optionTag2.readMoreLabel =
      localizationService.translate('readMoreLabel');

    const optionTagKit = new FooterTag();
    optionTagKit.tagName = 'Kit';
    optionTagKit.tagType = 'KIT';

    const optionTagGeneric = new FooterTag();
    optionTagGeneric.tagName = 'Generic';

    const optionTas3 = [optionTagKit, optionTagGeneric] as any;
    this.optionTag3.footerTag = optionTas3;
    this.optionTag3.functionCard = funzione;
    this.optionTag3.infoRoute = '/' + this.pathHome;
    this.optionTag3.background = 'secondary';
    this.optionTag3.date = '21/07/2022';
    this.optionTag3.tag = 'Tag';
    this.optionTag3.iconLink = assetUrl('img/iconLink.svg');
    this.optionTag3.iconName = 'Landscape';
    this.optionTag3.readMoreLabel =
      localizationService.translate('readMoreLabel');
  }

  openModalCustom() {
    const customBtn = [];
    const btn = {
      label: UI_LABELS_ANAC.CHIUDI,
      route: null,
      style: THEME_COLORS_ENUM.CUSTOM_TRANSPARENT,
      functionBtn: null,
    };
    customBtn.push(btn);
    this.genericModalService.openModalGenerico(
      'Leggi di piu\'',
      this.body,
      customBtn
    );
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
