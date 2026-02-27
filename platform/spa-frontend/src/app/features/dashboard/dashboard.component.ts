import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { StatsCardComponent } from '@shared/components/stats-card/stats-card.component';
import { LoadingComponent } from '@shared/components/loading/loading.component';
import { CollectionService } from '@core/services/collection.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, RouterLink, MatCardModule, MatButtonModule, MatIconModule, StatsCardComponent, LoadingComponent],
  template: `
    <div class="page-container">
      <div class="page-header">
        <h1>Dashboard</h1>
        <button mat-raised-button color="primary" routerLink="/collections/new">
          <mat-icon>add</mat-icon> Nuova Collezione
        </button>
      </div>

      <app-loading [loading]="loading" message="Caricamento dashboard..."></app-loading>

      <div class="stat-row" *ngIf="!loading">
        <app-stats-card icon="folder_open" [value]="stats.totalCollections" label="Collezioni" iconBg="#3f51b5"></app-stats-card>
        <app-stats-card icon="link" [value]="stats.totalUrls" label="URL Totali" iconBg="#009688"></app-stats-card>
        <app-stats-card icon="description" [value]="stats.totalFiles" label="File Trovati" iconBg="#ff9800"></app-stats-card>
        <app-stats-card icon="check_circle" [value]="stats.readyCollections" label="Pronte" iconBg="#4caf50"></app-stats-card>
      </div>

      <h2 class="mt-24">Collezioni Recenti</h2>
      <div class="card-grid" *ngIf="!loading">
        <mat-card *ngFor="let col of recentCollections" class="collection-card">
          <mat-card-header>
            <mat-icon mat-card-avatar [style.color]="col.source === 'cdx' ? '#ff9800' : '#4caf50'">
              {{ col.source === 'cdx' ? 'archive' : 'language' }}
            </mat-icon>
            <mat-card-title>{{ col.name }}</mat-card-title>
            <mat-card-subtitle>
              <span class="status-badge" [class]="col.status">{{ col.status }}</span>
            </mat-card-subtitle>
          </mat-card-header>
          <mat-card-content>
            <p class="root-url">{{ col.root_url }}</p>
            <div class="mini-stats">
              <span><mat-icon inline>link</mat-icon> {{ col.stats?.total_urls || 0 }} URL</span>
              <span><mat-icon inline>description</mat-icon> {{ col.stats?.total_files || 0 }} file</span>
            </div>
          </mat-card-content>
          <mat-card-actions>
            <a mat-button color="primary" [routerLink]="['/collections', col.id]">Dettaglio</a>
            <a mat-button [routerLink]="['/analysis', col.id]">Analisi</a>
          </mat-card-actions>
        </mat-card>
      </div>

      <div class="empty-state" *ngIf="!loading && recentCollections.length === 0">
        <mat-icon>folder_off</mat-icon>
        <p>Nessuna collezione trovata. Crea la tua prima collezione!</p>
        <button mat-raised-button color="primary" routerLink="/collections/new">
          Crea Collezione
        </button>
      </div>
    </div>
  `,
  styles: [`
    .collection-card {
      cursor: pointer;
      transition: box-shadow 0.2s;
      &:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.15); }
    }
    .root-url {
      font-size: 12px;
      color: #666;
      word-break: break-all;
      margin: 8px 0;
    }
    .mini-stats {
      display: flex;
      gap: 16px;
      font-size: 13px;
      color: #888;
      
      mat-icon { font-size: 16px; vertical-align: middle; }
    }
    .empty-state {
      text-align: center;
      padding: 60px 20px;
      color: #999;
      
      mat-icon { font-size: 64px; width: 64px; height: 64px; }
      p { margin: 16px 0; font-size: 16px; }
    }
  `],
})
export class DashboardComponent implements OnInit {
  loading = true;
  recentCollections: any[] = [];
  stats = { totalCollections: 0, totalUrls: 0, totalFiles: 0, readyCollections: 0 };

  constructor(private collectionService: CollectionService) {}

  ngOnInit() {
    this.collectionService.list({ size: 6 }).subscribe({
      next: (data) => {
        this.recentCollections = data.collections || [];
        this.stats.totalCollections = data.total || 0;
        this.stats.totalUrls = this.recentCollections.reduce((sum: number, c: any) => sum + (c.stats?.total_urls || 0), 0);
        this.stats.totalFiles = this.recentCollections.reduce((sum: number, c: any) => sum + (c.stats?.total_files || 0), 0);
        this.stats.readyCollections = this.recentCollections.filter((c: any) => c.status === 'ready').length;
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }
}
