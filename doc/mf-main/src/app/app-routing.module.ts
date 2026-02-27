import { AUTH_RUOLI, LEVEL_AUTH } from '@anacnpm/anac-lib-auth';
import { AnacEmptyRouteComponent } from '@anacnpm/anac-lib-ui-kit';
import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { ContentComponent } from './_core/components/content/content.component';
import { AnacDettaglioConfigurazioneComponent } from './_core/components/dettaglio-configurazione/anac-dettaglio-configurazione.component';
import { CONSTANTS } from './_shared/constants';
import { DevBypassAuthGuard } from './_shared/_auth/dev-bypass-auth.guard';

const routes: Routes = [
  {
    path: CONSTANTS.PATH_HOME,
    data: {
      breadcrumb: 'breadcrumb.ui-kit',
      code: '001',
      loa: LEVEL_AUTH.LIVELLO_AUTENTICAZIONE,
      roles: AUTH_RUOLI.SERVICE_ROLE,
    },
    component: ContentComponent,
    canActivate: [DevBypassAuthGuard],
    children: [
      {
        path: '',
        component: AnacDettaglioConfigurazioneComponent,
        data: { breadcrumb: 'breadcrumb.dettaglio', code: '001' },
      },
      {
        path: 'ui-kit',
        loadChildren: () =>
          import('./_core/components/ui-kit-component/ui.module').then(
            (m) => m.UiModule
          )
      },
      {
        path: '**', redirectTo: '/' + CONSTANTS.PATH_HOME
      },
    ],
  },
  { path: '**', component: AnacEmptyRouteComponent }];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule],
})
export class AppRoutingModule { }
