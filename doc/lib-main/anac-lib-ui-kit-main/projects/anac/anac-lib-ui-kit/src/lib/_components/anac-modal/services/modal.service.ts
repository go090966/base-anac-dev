import { LocalizationService } from '@anacnpm/anac-lib-language';
import { Injectable } from '@angular/core';
import { NgbModal, NgbModalOptions } from '@ng-bootstrap/ng-bootstrap';
import { Subject } from 'rxjs';
import { THEME_COLORS_ENUM, UI_LABELS_ANAC } from '../../../_models/constants';
import { GenericModalAnacComponent } from '../generic-modal/anac-generic-modal.component';
import { ModalOption } from '../model/modal-option';

@Injectable({
  providedIn: 'root'
})
export class ModalAnacService {
  customBtn = [];
  constructor(
    private modalService: NgbModal,
    private localizationService: LocalizationService,
  ) {
    this.customBtn = [];
    const btnAnnulla = {
      label: UI_LABELS_ANAC.ANNULLA,
      route: null,
      style: THEME_COLORS_ENUM.PRIMARY_OUTLINE,
      functionBtn: null
    };
    const btnContinua = {
      label: UI_LABELS_ANAC.CONTINUA,
      route: null,
      style: THEME_COLORS_ENUM.PRIMARY,
      functionBtn: null
    };
    this.customBtn.push(btnAnnulla);
    this.customBtn.push(btnContinua);
  }

  openModalGenerico(
    header, body, btnArray?, size?: 'sm' | 'lg' | 'xl', lang?: any,
    type?: 'success' | 'warning' | 'info' | 'danger' | 'bootstrap') {
    this.modalService.dismissAll();
    const opzioniEsistenzaPratiche = new ModalOption();
    opzioniEsistenzaPratiche.closable = false;
    opzioniEsistenzaPratiche.header = header;
    opzioniEsistenzaPratiche.body = body;
    opzioniEsistenzaPratiche.buttons = [];
    opzioniEsistenzaPratiche.type = 'info';
    if (type) {
      opzioniEsistenzaPratiche.type = type;
    }
    if (!btnArray) {
      if (lang) {
        this.customBtn[0].label = this.localizationService.translate('ui-kit.cancella');
        this.customBtn[1].label = this.localizationService.translate('ui-kit.ok');
      }
      opzioniEsistenzaPratiche.buttons = this.customBtn;
    } else {
      btnArray.forEach(btn => {
        opzioniEsistenzaPratiche.buttons.push(btn);
      });
    }
    const modalNotClosable: NgbModalOptions = { backdrop: 'static', keyboard: false, centered: true, size };
    const subject = new Subject<boolean>();
    const modal = this.modalService.open(GenericModalAnacComponent, modalNotClosable);
    modal.componentInstance.options = opzioniEsistenzaPratiche;
    modal.componentInstance.subject = subject;
  }

  openModalErrore(body, btnArray?, noHome?, lang?: any, title?: string) {
    this.modalService.dismissAll();
    const opzioniEsistenzaPratiche = new ModalOption();
    opzioniEsistenzaPratiche.closable = false;
    opzioniEsistenzaPratiche.header = this.localizationService.translate('ui-kit.attenzione');
    if (title) {
      opzioniEsistenzaPratiche.header = title;
    }
    opzioniEsistenzaPratiche.body = body;
    opzioniEsistenzaPratiche.buttons = [];
    opzioniEsistenzaPratiche.type = 'danger';
    if (!btnArray) {
      const routeLink = noHome ? null : '/home';
      opzioniEsistenzaPratiche.buttons.push({
        label: this.localizationService.translate('ui-kit.chiudi'),
        route: routeLink,
        style: THEME_COLORS_ENUM.PRIMARY,
        functionBtn: null
      });
    } else {
      btnArray.forEach(btn => {
        opzioniEsistenzaPratiche.buttons.push(btn);
      });
    }
    const modalNotClosable: NgbModalOptions = { backdrop: 'static', keyboard: false, centered: true };
    const subject = new Subject<boolean>();
    const modal = this.modalService.open(GenericModalAnacComponent, modalNotClosable);
    modal.componentInstance.options = opzioniEsistenzaPratiche;
    modal.componentInstance.subject = subject;
  }

  openModalWarning(body, btnArray?, noHome?, lang?: string, title?: string) {
    this.modalService.dismissAll();
    const opzioniEsistenzaPratiche = new ModalOption();
    opzioniEsistenzaPratiche.closable = false;
    opzioniEsistenzaPratiche.header = this.localizationService.translate('ui-kit.attenzione');
    if (title) {
      opzioniEsistenzaPratiche.header = title;
    }
    opzioniEsistenzaPratiche.body = body;
    opzioniEsistenzaPratiche.buttons = [];
    opzioniEsistenzaPratiche.type = 'warning';
    if (!btnArray) {
      const routeLink = noHome ? null : '/home';
      opzioniEsistenzaPratiche.buttons.push({
        label: this.localizationService.translate('ui-kit.chiudi'),
        route: routeLink,
        style: THEME_COLORS_ENUM.PRIMARY,
        functionBtn: null
      });
    } else {
      btnArray.forEach(btn => {
        opzioniEsistenzaPratiche.buttons.push(btn);
      });
    }
    const modalNotClosable: NgbModalOptions = { backdrop: 'static', keyboard: false, centered: true };
    const subject = new Subject<boolean>();
    const modal = this.modalService.open(GenericModalAnacComponent, modalNotClosable);
    modal.componentInstance.options = opzioniEsistenzaPratiche;
    modal.componentInstance.subject = subject;
  }

  openModalInfo(body, btnArray?, noHome?, lang?: string, title?: string) {
    this.modalService.dismissAll();
    const opzioniEsistenzaPratiche = new ModalOption();
    opzioniEsistenzaPratiche.closable = false;
    opzioniEsistenzaPratiche.header = 'Info';
    if (title) {
      opzioniEsistenzaPratiche.header = title;
    }
    opzioniEsistenzaPratiche.body = body;
    opzioniEsistenzaPratiche.buttons = [];
    opzioniEsistenzaPratiche.type = 'info';
    if (!btnArray) {
      const routeLink = noHome ? null : '/home';
      opzioniEsistenzaPratiche.buttons.push({
        label: this.localizationService.translate('ui-kit.chiudi'),
        route: routeLink,
        style: THEME_COLORS_ENUM.PRIMARY,
        functionBtn: null
      });
    } else {
      btnArray.forEach(btn => {
        opzioniEsistenzaPratiche.buttons.push(btn);
      });
    }
    const modalNotClosable: NgbModalOptions = { backdrop: 'static', keyboard: false, centered: true };
    const subject = new Subject<boolean>();
    const modal = this.modalService.open(GenericModalAnacComponent, modalNotClosable);
    modal.componentInstance.options = opzioniEsistenzaPratiche;
    modal.componentInstance.subject = subject;
  }

  openModalSuccess(body, btnArray?, noHome?, lang?: string, title?: string) {
    this.modalService.dismissAll();
    const opzioniEsistenzaPratiche = new ModalOption();
    opzioniEsistenzaPratiche.closable = false;
    opzioniEsistenzaPratiche.header = 'Ok';
    if (title) {
      opzioniEsistenzaPratiche.header = title;
    }
    opzioniEsistenzaPratiche.body = body;
    opzioniEsistenzaPratiche.buttons = [];
    opzioniEsistenzaPratiche.type = 'success';
    if (!btnArray) {
      const routeLink = noHome ? null : '/home';
      opzioniEsistenzaPratiche.buttons.push({
        label: this.localizationService.translate('ui-kit.chiudi'),
        route: routeLink,
        style: THEME_COLORS_ENUM.PRIMARY,
        functionBtn: null
      });
    } else {
      btnArray.forEach(btn => {
        opzioniEsistenzaPratiche.buttons.push(btn);
      });
    }
    const modalNotClosable: NgbModalOptions = { backdrop: 'static', keyboard: false, centered: true };
    const subject = new Subject<boolean>();
    const modal = this.modalService.open(GenericModalAnacComponent, modalNotClosable);
    modal.componentInstance.options = opzioniEsistenzaPratiche;
    modal.componentInstance.subject = subject;
  }
}


