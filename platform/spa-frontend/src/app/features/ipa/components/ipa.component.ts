import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterLink, Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatListModule } from '@angular/material/list';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { LoadingComponent } from '@shared/components/loading/loading.component';
import { IpaService } from '@core/services/ipa.service';

@Component({
  selector: 'app-ipa',
  standalone: true,
  imports: [
    CommonModule, FormsModule, RouterLink,
    MatCardModule, MatInputModule, MatFormFieldModule, MatButtonModule,
    MatIconModule, MatListModule, MatSnackBarModule, MatProgressSpinnerModule,
    LoadingComponent,
  ],
  template: `
    <div class="page-container" style="max-width: 900px;">
      <h1>Ricerca Pubblica Amministrazione (IPA)</h1>

      <mat-card class="search-box">
        <mat-card-content>
          <div class="search-row">
            <mat-form-field appearance="outline" class="flex-1">
              <mat-label>Cerca ente (es. Comune di Roma)</mat-label>
              <input matInput [(ngModel)]="query" (keydown.enter)="searchPA()" placeholder="Nome ente pubblico">
              <mat-icon matSuffix>business</mat-icon>
            </mat-form-field>
            <button mat-raised-button color="primary" (click)="searchPA()" [disabled]="searching">Cerca</button>
          </div>
        </mat-card-content>
      </mat-card>

      <app-loading [loading]="searching" message="Ricerca IPA..."></app-loading>

      <div class="results" *ngIf="paResults.length > 0">
        <mat-card *ngFor="let pa of paResults" class="pa-card" (click)="selectPA(pa)">
          <mat-card-content>
            <div class="pa-header">
              <mat-icon color="primary">account_balance</mat-icon>
              <div>
                <h3>{{ pa.denominazione }}</h3>
                <div class="pa-meta">
                  <span>Codice: <strong>{{ pa.codice_ipa }}</strong></span>
                  <span *ngIf="pa.tipologia"> · {{ pa.tipologia }}</span>
                  <span *ngIf="pa.regione"> · {{ pa.regione }}</span>
                </div>
              </div>
            </div>
          </mat-card-content>
        </mat-card>
      </div>

      <div *ngIf="!searching && searched && paResults.length === 0" class="empty-state">
        <mat-icon>search_off</mat-icon>
        <h3>Nessun ente trovato</h3>
        <p>Verifica il nome e riprova</p>
      </div>

      <!-- PA Detail / AT URL Detection -->
      <mat-card *ngIf="selectedPA" class="detail-card">
        <mat-card-header>
          <mat-icon mat-card-avatar color="primary">account_balance</mat-icon>
          <mat-card-title>{{ selectedPA.denominazione }}</mat-card-title>
          <mat-card-subtitle>{{ selectedPA.codice_ipa }} · {{ selectedPA.tipologia }}</mat-card-subtitle>
        </mat-card-header>
        <mat-card-content>
          <mat-list>
            <mat-list-item *ngIf="selectedPA.sito_istituzionale">
              <mat-icon matListItemIcon>language</mat-icon>
              <span matListItemTitle>Sito istituzionale</span>
              <span matListItemLine><a [href]="selectedPA.sito_istituzionale" target="_blank">{{ selectedPA.sito_istituzionale }}</a></span>
            </mat-list-item>
            <mat-list-item *ngIf="selectedPA.indirizzo">
              <mat-icon matListItemIcon>location_on</mat-icon>
              <span matListItemTitle>Indirizzo</span>
              <span matListItemLine>{{ selectedPA.indirizzo }}, {{ selectedPA.comune }} ({{ selectedPA.provincia }})</span>
            </mat-list-item>
            <mat-list-item *ngIf="selectedPA.pec">
              <mat-icon matListItemIcon>email</mat-icon>
              <span matListItemTitle>PEC</span>
              <span matListItemLine>{{ selectedPA.pec }}</span>
            </mat-list-item>
          </mat-list>

          <!-- Transparency URL Detection -->
          <div class="at-section" *ngIf="transparencyUrl !== null">
            <h3>
              <mat-icon [style.color]="transparencyUrl ? '#4caf50' : '#f44336'">
                {{ transparencyUrl ? 'check_circle' : 'cancel' }}
              </mat-icon>
              Amministrazione Trasparente
            </h3>
            <div *ngIf="transparencyUrl" class="at-url">
              <a [href]="transparencyUrl" target="_blank">{{ transparencyUrl }}</a>
              <button mat-raised-button color="primary" (click)="createFromPA()" style="margin-left: 12px;">
                <mat-icon>add</mat-icon> Crea Collezione
              </button>
            </div>
            <p *ngIf="!transparencyUrl" class="text-warn">
              Nessuna sezione AT trovata sul sito istituzionale.
            </p>
          </div>

          <div *ngIf="detectingAT" class="detecting">
            <mat-spinner diameter="24"></mat-spinner>
            <span>Ricerca URL Amministrazione Trasparente...</span>
          </div>
        </mat-card-content>
      </mat-card>
    </div>
  `,
  styles: [`
    .search-row { display: flex; gap: 12px; align-items: center; }
    .flex-1 { flex: 1; }
    .pa-card { margin-bottom: 8px; cursor: pointer; transition: box-shadow 0.2s; &:hover { box-shadow: 0 4px 12px rgba(0,0,0,.15); } }
    .pa-header { display: flex; gap: 12px; align-items: flex-start; }
    .pa-header h3 { margin: 0; }
    .pa-meta { font-size: 13px; color: #666; }
    .detail-card { margin-top: 24px; }
    .at-section { margin-top: 16px; padding: 16px; background: #f5f5f5; border-radius: 8px; }
    .at-section h3 { display: flex; align-items: center; gap: 8px; margin: 0 0 8px; }
    .at-url { display: flex; align-items: center; }
    .at-url a { color: #3f51b5; word-break: break-all; }
    .detecting { display: flex; align-items: center; gap: 12px; margin-top: 16px; color: #666; }
    .empty-state { text-align: center; padding: 48px; color: #999; mat-icon { font-size: 64px; width: 64px; height: 64px; } }
  `],
})
export class IpaComponent {
  query = '';
  searching = false;
  searched = false;
  paResults: any[] = [];
  selectedPA: any = null;
  transparencyUrl: string | null = null;
  detectingAT = false;

  constructor(
    private ipaService: IpaService,
    private router: Router,
    private snackBar: MatSnackBar,
  ) {}

  searchPA() {
    if (!this.query.trim()) return;
    this.searching = true;
    this.searched = true;
    this.selectedPA = null;
    this.transparencyUrl = null;

    this.ipaService.search(this.query).subscribe({
      next: (res: any) => {
        this.paResults = res.results || [];
        this.searching = false;
      },
      error: () => { this.searching = false; },
    });
  }

  selectPA(pa: any) {
    this.selectedPA = pa;
    this.transparencyUrl = null;
    if (pa.sito_istituzionale) {
      this.detectingAT = true;
      this.ipaService.getTransparencyUrl(pa.codice_ipa).subscribe({
        next: (res: any) => {
          this.transparencyUrl = res.transparency_url || '';
          this.detectingAT = false;
        },
        error: () => { this.detectingAT = false; this.transparencyUrl = ''; },
      });
    }
  }

  createFromPA() {
    if (!this.transparencyUrl || !this.selectedPA) return;
    this.router.navigate(['/collections/new'], {
      queryParams: {
        name: this.selectedPA.denominazione,
        url: this.transparencyUrl,
        pa_code: this.selectedPA.codice_ipa,
      },
    });
  }
}
