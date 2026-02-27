import {
  AUTH_RUOLI,
  AuthBusService,
  LEVEL_AUTH, ServiziBusService
} from '@anacnpm/anac-lib-auth';
import { AnacLibToastService } from '@anacnpm/anac-lib-ui-kit';
import { Injectable, Optional } from '@angular/core';
import { Router } from '@angular/router';
import { NGXLogger } from 'ngx-logger';
import { Subscription } from 'rxjs';
import { CardInfoAttiveServizioFrontendApiImpl } from 'src/app/_core/services/API/cardInfoAttiveServizioFrontendApiImpl.service';
import {
  SingleSpaProps,
  singleSpaPropsSubject
} from 'src/single-spa/single-spa-props';

@Injectable({
  providedIn: 'root',
})
export class AnacAuthService {
  static roles: any;
  static livelloAutenticazione: any;
  static ANAC_ISTANCE = 'auth-anac';
  static ANAC_FE_BUS = 'auth-anac-mf';

  public INFO_CARD_ATTIVE = null as any;


  loadAuth = false;
  singleSpaProps!: SingleSpaProps;
  subscription!: Subscription;

  // OR if you don't need to access `singleSpaProps` inside the component
  // then create `Observable` property and use it in template with `async` pipe.
  singleSpaProps$ = singleSpaPropsSubject.asObservable();
  constructor(
    private logger: NGXLogger,
    private authBusService: AuthBusService,
    private serviziBusService: ServiziBusService,
    private cardInfoAttiveByServizio: CardInfoAttiveServizioFrontendApiImpl,
    private anacLibToastService: AnacLibToastService,
    @Optional() private router: Router,
  ) {
    this.authBusService.istanceAuth();
    this.serviziBusService.istanceService();
  }

  /*
* Init del Servizio AnacAuthService
   *
   * @param app nome del servizio da cercare
   * @param path endpoint del MS
    */
  async init(app: any, path: any) {
    this.subscription = singleSpaPropsSubject.subscribe((props) => {
      this.singleSpaProps = props;
      this.initBehavioursSubject();
    });
    await this.getConfigRouting(app, path);
  }

  initBehavioursSubject() {
    (this.singleSpaProps as any).behaviourSubject
      .getIstance()
      .subscribe((t: any) => {
        this.authBusService.setAuth(t);
        this.loadAuth = true;
      });
    (this.singleSpaProps as any).behaviourSubject
      .getService()
      .subscribe((s: any) => {
        this.serviziBusService.setService(s);
      });
  }


  /*
  * Configura il routing dell'applicazione chiamando un MS che resituisce un subSet di informazioni sul MF
     *
     * @param app nome del servizio da cercare
     * @param path endpoint del MS
      */

  async getConfigRouting(app: any, path: any) {
    try {
      console.log('getConfigRouting');
      const info = await this.cardInfoAttiveByServizio
        .informazioniCardAttivePerIdServizio(app, path)
        .toPromise();
      if (!info) {
        this.router.navigate(['/auth-anac/mf-out-of-service'],
          { queryParams: { code: '001', mf: app } });
        throw new Error('Errore caricamento informazioni servizio');
      } else {
        this.INFO_CARD_ATTIVE = info;
        AnacAuthService.roles = info?.ruoli;
        console.log('CARD: ', info);
        const usoInterno = info?.usoAnac;
        // check se è un servizio di BO o INT
        if (usoInterno) {
          if (!AnacAuthService.roles?.length) {
            AnacAuthService.roles = [];
          }
          if (info?.interno) {
            AnacAuthService.roles.push('INT');
          }
          if (info?.backoffice) {
            AnacAuthService.roles.push('BO');
          }
        }

        AnacAuthService.livelloAutenticazione = info?.livelloAutenticazione;
        this.router.config = this.modificaRoutingInfoServizio(
          this.router.config,
          AnacAuthService.roles,
          AnacAuthService.livelloAutenticazione
        );
        if (!info.attivo) {
          this.router.navigate(['/auth-anac/mf-out-of-service'],
            { queryParams: { code: '002', mf: app } });
        }
      }
    } catch (error) {
      this.logger.error(
        'Errore durante il recupero dei dati associati al Microfrontend'
      );
      this.anacLibToastService.alertToast(
        'Errore durante il recupero dei dati associati al Microfrontend'
      );
      this.router.navigate(['/auth-anac/mf-out-of-service'],
        { queryParams: { code: '001', mf: app } });
      throw error;
    }
  }


  /*
    * Modifica delle informazioni relative al routing ottenute dinamicamente dal Servizio
       *
       * @param data Json Route dell'applicativo angular
       * @param roles ruoli ottenuti sostituiti se trova AUTH_RUOLI.SERVICE_ROLE in data.roles
       * @param livelloAutenticazione livello Auth ottenuto dal servizio e sostituito se trova LEVEL_AUTH.LIVELLO_AUTENTICAZION in data.loa
        */

  modificaRoutingInfoServizio(data: any, roles: any, livelloAutenticazione: number) {
    data?.forEach((element: any) => {
      if (
        element?.data?.roles &&
        element?.data?.roles === AUTH_RUOLI.SERVICE_ROLE
      ) {
        if (!roles || !roles?.length || (roles?.length && roles[0] === '')) {
          element.data.roles = [];
        }
        element.data.roles = roles;
      }
      if (element?.data?.loa &&
        element?.data?.loa === LEVEL_AUTH.LIVELLO_AUTENTICAZIONE) {
        if (livelloAutenticazione === null
          || livelloAutenticazione === undefined
          || livelloAutenticazione === 0
          || livelloAutenticazione < 1
          || livelloAutenticazione > 4) {
          element.data.loa = '1';
        }
        element.data.loa = livelloAutenticazione.toString();
      }
      if (element?.children?.length) {
        element.children = this.modificaRoutingInfoServizio(element?.children, roles, livelloAutenticazione);
      }
    });
    return data;
  }

}
