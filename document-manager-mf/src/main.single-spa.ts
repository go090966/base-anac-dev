import { enableProdMode, NgZone } from '@angular/core';
import { platformBrowserDynamic } from '@angular/platform-browser-dynamic';
import { Router, NavigationStart } from '@angular/router';
import { singleSpaAngular, getSingleSpaExtraProviders } from 'single-spa-angular';
import { AppModule } from './app/app.module';
import { environment } from './environments/environment';
import { singleSpaPropsSubject } from './single-spa/single-spa-props';
import { setPublicPath } from 'systemjs-webpack-interop';
import { CONSTANTS } from './app/shared/constants';

if (environment.production) {
  enableProdMode();
}

const lifecycles = singleSpaAngular({
  bootstrapFunction: singleSpaProps => {
    singleSpaPropsSubject.next(singleSpaProps);
    return platformBrowserDynamic(getSingleSpaExtraProviders()).bootstrapModule(AppModule);
  },
  template: '<dm-root />',
  Router,
  NavigationStart,
  NgZone
});

export const bootstrap = [
  async () => {
    return setPublicPath(CONSTANTS.MF_UUID);
  },
  lifecycles.bootstrap,
];
export const mount = lifecycles.mount;
export const unmount = lifecycles.unmount;