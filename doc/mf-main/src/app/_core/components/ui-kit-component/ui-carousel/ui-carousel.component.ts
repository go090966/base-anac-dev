import { LocalizationService } from '@anacnpm/anac-lib-language';
import {
  AnacCardOptions,
  ButtonSize,
  CarouselElement,
  ModalAnacService,
  ThemeColor,
  THEME_COLORS_ENUM,
  UI_LABELS_ANAC,
  AnacLibToastService,
} from '@anacnpm/anac-lib-ui-kit';
import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { HighlightAutoResult } from 'ngx-highlightjs';
import { CONSTANTS } from 'src/app/_shared/constants';
import { assetUrl } from 'src/single-spa/asset-url';

@Component({
  selector: 'anac-ui-kit-ui-carousel',
  templateUrl: './ui-carousel.component.html',
  styleUrls: ['./ui-carousel.component.scss'],
})
export class UiCarouselComponent implements OnInit {
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  pathHome = CONSTANTS.PATH_HOME;
  codePage = '';
  codeTS = `
  // ui-carousel.component.ts
  themeColor = ThemeColor;
  buttonSize = ButtonSize;
  pathHome = CONSTANTS.PATH_HOME;

  ngOnInit(): void {
    this.popolaCarousel();
  }
  popolaCarousel() {
    const funzione = async (): Promise<void> => {
      this.openModalCustom();
    };

    for (let index = 0; index < 5; index++) {
      const element = new CarouselElement();
      // carousel element
      element.title = 'News ' + (index + 1).toString();
      element.body = this.body;

      // option card
      const option = new AnacCardOptions();
      option.functionCard = funzione;
      option.background = 'secondary';
      option.date = '19/07/2022';
      option.tag = 'News';
      option.iconLink = assetUrl('img/iconLink.svg');
      option.iconName = 'Landscape';
      element.option = option;
      this.elements.push(element);

    }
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
    this.genericModalService.openModalGenerico('Leggi di piu\'', this.body, customBtn, 'xl');
  }

  `;
  codeHTML = `
  <!-- UI-CAROUSER  ui-carousel.component.html -->

  <lib-anac-carousel [title]="'News'" [elements]="elements" [arrow]="false" [readAll]="'/'+pathHome" [readAllLabel]="readAllLabel"></lib-anac-carousel>

  <!-- UI-CAROUSER  -->`;
  currentMode: 'descrizione' | 'ts' | 'html' = 'descrizione';
  response?: HighlightAutoResult;

  elements = [] as Array<CarouselElement>;
  body =
    '<strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has been the industry\'s standard dummy text ever since the 1500s, when an unknown printer took a galley of type and scrambled it to make a type specimen book. It has survived not only five centuries, but also the leap into electronic typesetting,  remaining essentially unchanged. It was popularised in the 1960s with the release of Letraset sheets containing <em>Lorem Ipsum</em> passages, and more recently with desktop publishing software like Aldus PageMaker including versions of <em>Lorem Ipsum</em>.';
  constructor(
    private genericModalService: ModalAnacService,
    private localizationService: LocalizationService,
    private activateRoute: ActivatedRoute,
    private toasterService: AnacLibToastService,
  ) {}

  readAllLabel = this.localizationService.translate('Leggi tutto');

  ngOnInit(): void {
    console.log(this.localizationService.getLang());
    this.popolaCarousel();
    this.initCode();
  }

  initCode() {
    this.activateRoute?.data?.subscribe((val) => {
      this.codePage = CONSTANTS.CODE_APP + '.' + val?.code;
    });
  }

  popolaCarousel() {
    const funzione = async (): Promise<void> => {
      this.openModalCustom();
    };

    for (let index = 0; index < 5; index++) {
      const element = new CarouselElement();
      // carousel element
      element.title = 'News ' + (index + 1).toString();
      element.body = this.body;

      // option card
      const option = new AnacCardOptions();
      option.functionCard = funzione;
      option.background = 'secondary';
      option.date = '19/07/2022';
      option.tag = 'News';
      option.iconLink = assetUrl('img/iconLink.svg');
      option.iconName = 'Landscape';
      option.readMoreLabel =
        this.localizationService.translate('readMoreLabel');
      element.option = option;

      this.elements.push(element);
    }
  }

  openModalCustom() {
    const customBtn = [];
    const btn = {
      label: 'Close',
      route: null,
      style: THEME_COLORS_ENUM.CUSTOM_TRANSPARENT,
      functionBtn: null,
    };
    customBtn.push(btn);
    this.genericModalService.openModalGenerico(
      this.localizationService.translate('readMoreLabel'),
      this.body,
      customBtn,
      'xl'
    );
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
