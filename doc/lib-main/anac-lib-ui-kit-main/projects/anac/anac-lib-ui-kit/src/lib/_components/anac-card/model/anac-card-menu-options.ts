import { FooterTag, FooterTarget } from './anac-card-options';
export class AnacCardMenuOptions {
  title?: string;
  readMore?: string;
  guidaRapida?: string;
  serviceLink?: string;
  servizioEsternoUrl?: string;
  footerTag?: [FooterTag];
  footerTarget?: [FooterTarget];
  onlyAuth?: boolean;
  roles = [];
  language?: string;
  disabled?: boolean;
}
