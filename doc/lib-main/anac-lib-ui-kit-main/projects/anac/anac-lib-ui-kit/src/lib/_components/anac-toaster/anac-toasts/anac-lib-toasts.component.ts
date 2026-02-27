import { Component, TemplateRef } from '@angular/core';
import { AnacLibToastService } from '../_services/anac-lib-toast.services';

@Component({
  selector: 'anac-lib-toasts',
  templateUrl: './anac-lib-toasts.component.html',
  styleUrls: ['./anac-lib-toasts.component.scss'],
  // tslint:disable-next-line:no-host-metadata-property
  host: { '[class.ngb-toasts]': 'true' }
})
export class AnacLibToastsComponent {
  isTemplate(toast) { return toast.textOrTpl instanceof TemplateRef; }
  constructor(
    public toasterService: AnacLibToastService
  ) { }



}
