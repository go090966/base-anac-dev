import { LocalizationService } from '@anacnpm/anac-lib-language';
import { Component } from '@angular/core';

@Component({
  selector: 'ui-kit-app-page-not-found',
  templateUrl: './page-not-found.component.html',
  styleUrls: ['./page-not-found.component.scss']
})
export class PageNotFoundComponent {

  constructor(
    private localizationService: LocalizationService
  ) { }
  
  pageNotFound = this.localizationService.translate('pageNotFound');
  backToHomepage = this.localizationService.translate('backToHomepage');
  

}
