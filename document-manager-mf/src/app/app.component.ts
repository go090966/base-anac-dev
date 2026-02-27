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
              <div class="tspl-brand__title">Document Manager</div>
              <div class="tspl-brand__subtitle">Gestione documentale e Trasparenza</div>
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
             routerLinkActive="active">
            <i class="fas fa-robot"></i>
            RAG Chat
          </a>
          <a class="tspl-nav-link"
             routerLink="/analysis"
             routerLinkActive="active">
            <i class="fas fa-chart-line"></i>
            Analisi
          </a>
          <a class="tspl-nav-link"
             [routerLink]="['/', CONSTANTS.PATH_HOME]"
             routerLinkActive="active"
             [routerLinkActiveOptions]="{exact: false}">
            <i class="fas fa-folder-open"></i>
            Documenti
          </a>
          <a class="tspl-nav-link"
             routerLink="/external-documents"
             routerLinkActive="active"
             [routerLinkActiveOptions]="{exact: false}">
            <i class="fas fa-database"></i>
            Ricerca ES
          </a>
        </div>
      </nav>

      <!-- Contenuto principale -->
      <main class="tspl-main">
        <router-outlet></router-outlet>
      </main>
    </div>
  `,
    styles: []
})
export class AppComponent {
    title = 'Document Manager';
    CONSTANTS = CONSTANTS;
}
