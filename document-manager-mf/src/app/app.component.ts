import { Component } from '@angular/core';
import { CONSTANTS } from './shared/constants';

@Component({
    selector: 'dm-root',
    template: `
    <div class="tspl-app">
      <!-- Header TSPL -->
      <header class="tspl-header">
        <div class="tspl-header-inner">
          <a class="tspl-brand" [routerLink]="['/']">
            <img src="assets/img/anac-logo.png" alt="ANAC - Autorità Nazionale Anticorruzione" class="tspl-brand-logo">
            <span class="tspl-brand-divider"></span>
            <div>
              <div class="tspl-brand__title">PA Monitor</div>
              <div class="tspl-brand__subtitle">Sentiment e Indicatori</div>
            </div>
          </a>
          <div class="tspl-header__actions">
            <span><i class="fas fa-user-circle"></i> Area riservata</span>
          </div>
        </div>
      </header>

      <!-- Navigazione secondaria -->
      <nav class="tspl-nav">
        <div class="tspl-nav-inner">
          <a class="tspl-nav-link"
             routerLink="/transparency"
             routerLinkActive="active"
             [routerLinkActiveOptions]="{exact: true}">
            <i class="fas fa-landmark"></i>
            Trasparenza PA
          </a>
          <a class="tspl-nav-link"
             routerLink="/trasparenza"
             routerLinkActive="active">
            <i class="fas fa-check-double"></i>
            Verifica Conformità AT
          </a>
          <a class="tspl-nav-link"
             routerLink="/rag-chat"
             routerLinkActive="active"
             [routerLinkActiveOptions]="{exact: false}">
            RAG Chat
          </a>
           <span class="tspl-nav-link disabled"
             aria-disabled="true"
             title="Funzionalità temporaneamente disattivata">
            <i class="fas fa-chart-line"></i>
            Analisi
           </span>
          <a class="tspl-nav-link"
             routerLink="/indicatori-rischio"
             routerLinkActive="active"
             [routerLinkActiveOptions]="{exact: false}">
            Indicatori Rischio
          </a>
          <a class="tspl-nav-link"
             routerLink="/news-monitoring"
             routerLinkActive="active"
             [routerLinkActiveOptions]="{exact: false}">
            Monitoraggio Mediatico
          </a>
        </div>
      </nav>

      <!-- Contenuto principale -->
      <main class="tspl-main">
        <router-outlet></router-outlet>
      </main>
    </div>
  `,
    styles: [`.tspl-nav-link.disabled{opacity:.5;cursor:not-allowed;pointer-events:none;filter:grayscale(30%)}`]
})
  export class AppComponent {
    title = 'PA Monitor';
    CONSTANTS = CONSTANTS;
}
