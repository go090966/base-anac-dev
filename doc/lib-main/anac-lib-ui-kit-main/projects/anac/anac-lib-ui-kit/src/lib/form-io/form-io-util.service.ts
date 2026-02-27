import { Injectable } from '@angular/core';

@Injectable({
  providedIn: 'root'
})
export class FormIoUtilService {

  private optionsFormio: object = {
    submitMessage: '',
    disableAlerts: true,
    noAlerts: true,
    saveDraft: true,
    noDefaultSubmitButton: true,
  };

  private renderOptionsFormio: object = {
    buttonSettings: {
      showCancel: false
    },
    breadcrumbSettings: {
      clickable: false
    },
    language: 'it',
    i18n: {
      it: { }
    }
  };

  getOptionsForm() {
    return this.optionsFormio;
  }

  getRenderOptionsForm() {
    return this.renderOptionsFormio;
  }
}
