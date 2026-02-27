
import { Injectable } from '@angular/core';
import { LocalizationService } from './anac-localization.service';

/**
 * Class representing the localization util
 */
@Injectable({
  providedIn: 'root'
})
export class LocalizationUtilService {

  constructor(
    private localizationService: LocalizationService,
  ) {

  }
  getLabelFromLanguage() {
    const lang = this.localizationService.getLang();
    switch (lang) {
      case 'it-IT':
        return 'labelIt';
      case 'en-EN':
        return 'labelEn';
      default:
        return 'labelIt';
    }
  }
}
