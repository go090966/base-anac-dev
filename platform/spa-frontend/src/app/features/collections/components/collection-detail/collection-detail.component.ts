import { Component, OnInit, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTabsModule } from '@angular/material/tabs';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatMenuModule } from '@angular/material/menu';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatDividerModule } from '@angular/material/divider';
import { MatDialog, MatDialogModule } from '@angular/material/dialog';
import { StatsCardComponent } from '@shared/components/stats-card/stats-card.component';
import { LoadingComponent } from '@shared/components/loading/loading.component';
import { TreeViewerComponent } from '@shared/components/tree-viewer/tree-viewer.component';
import { ConfirmDialogComponent } from '@shared/components/confirm-dialog/confirm-dialog.component';
import { CollectionService } from '@core/services/collection.service';

@Component({
  selector: 'app-collection-detail',
  standalone: true,
  imports: [
    CommonModule, RouterLink,
    MatCardModule, MatButtonModule, MatIconModule, MatTabsModule,
    MatSnackBarModule, MatMenuModule, MatProgressBarModule, MatDialogModule, MatDividerModule,
    StatsCardComponent, LoadingComponent, TreeViewerComponent,
  ],
  template: `
    <div class="page-container" *ngIf="collection">
      <div class="page-header">
        <div>
          <h1>{{ collection.name }}</h1>
          <p class="subtitle">{{ collection.root_url }}</p>
        </div>
        <div class="actions">
          <button mat-raised-button color="primary" [matMenuTriggerFor]="actionMenu">
            <mat-icon>play_arrow</mat-icon> Azioni
          </button>
          <mat-menu #actionMenu="matMenu">
            <button mat-menu-item (click)="runDiscover()">
              <mat-icon>search</mat-icon> Avvia Discovery
            </button>
            <button mat-menu-item (click)="runEnrich('http')">
              <mat-icon>enhanced_encryption</mat-icon> Enrichment HTTP
            </button>
            <button mat-menu-item (click)="runEnrich('full')">
              <mat-icon>auto_fix_high</mat-icon> Enrichment Completo
            </button>
            <button mat-menu-item (click)="runClassify()">
              <mat-icon>category</mat-icon> Classifica
            </button>
            <mat-divider></mat-divider>
            <button mat-menu-item (click)="exportCsv()">
              <mat-icon>download</mat-icon> Esporta CSV
            </button>
            <button mat-menu-item (click)="confirmDelete()" class="text-warn">
              <mat-icon color="warn">delete</mat-icon> Elimina
            </button>
          </mat-menu>
          <a mat-raised-button [routerLink]="['/analysis', collection.id]">
            <mat-icon>analytics</mat-icon> Analisi
          </a>
          <a mat-raised-button [routerLink]="['/chat', collection.id]">
            <mat-icon>chat</mat-icon> Chat AI
          </a>
        </div>
      </div>

      <span class="status-badge" [class]="collection.status" style="margin-bottom:16px;display:inline-block">
        {{ collection.status }}
      </span>

      <!-- Progress if job running -->
      <mat-card *ngIf="activeJob" class="mb-16">
        <mat-card-content>
          <div class="flex items-center gap-16">
            <mat-icon class="spin">sync</mat-icon>
            <div class="flex-1">
              <strong>{{ activeJob.type }}</strong> — {{ activeJob.message }}
              <mat-progress-bar mode="determinate" [value]="activeJob.progress"></mat-progress-bar>
            </div>
            <span>{{ activeJob.progress }}%</span>
          </div>
        </mat-card-content>
      </mat-card>

      <div class="stat-row">
        <app-stats-card icon="link" [value]="collection.stats?.total_urls || 0" label="URL Totali" iconBg="#3f51b5"></app-stats-card>
        <app-stats-card icon="description" [value]="collection.stats?.total_files || 0" label="File" iconBg="#009688"></app-stats-card>
        <app-stats-card icon="storage" [value]="formatSize(collection.stats?.total_size_bytes || 0)" label="Dimensione" iconBg="#ff9800"></app-stats-card>
      </div>

      <mat-tab-group>
        <mat-tab label="URL Entries">
          <div class="tab-content">
            <app-loading [loading]="entriesLoading"></app-loading>
            <table class="entries-table" *ngIf="!entriesLoading && entries.length > 0">
              <thead>
                <tr>
                  <th>Filename</th>
                  <th>Tipo</th>
                  <th>Sezione AT</th>
                  <th>Stato Enrichment</th>
                  <th>URL</th>
                </tr>
              </thead>
              <tbody>
                <tr *ngFor="let entry of entries">
                  <td class="filename">{{ entry.filename || '—' }}</td>
                  <td><span class="ext-badge">{{ entry.extension || '?' }}</span></td>
                  <td>{{ entry.structure_metadata?.at_section_l1 || '—' }}</td>
                  <td>
                    <mat-icon [style.color]="entry.enrichment_status?.http === 'done' ? '#4caf50' : '#ccc'" style="font-size:16px">circle</mat-icon>
                    <mat-icon [style.color]="entry.enrichment_status?.file === 'done' ? '#4caf50' : '#ccc'" style="font-size:16px">circle</mat-icon>
                    <mat-icon [style.color]="entry.enrichment_status?.structure === 'done' ? '#4caf50' : '#ccc'" style="font-size:16px">circle</mat-icon>
                  </td>
                  <td class="url-cell">
                    <a [href]="entry.archive_url || entry.original_url" target="_blank" rel="noopener">
                      {{ truncateUrl(entry.original_url) }}
                    </a>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </mat-tab>

        <mat-tab label="Albero AT">
          <div class="tab-content">
            <app-loading [loading]="treeLoading" message="Costruzione albero..."></app-loading>
            <app-tree-viewer *ngIf="!treeLoading" [tree]="treeData"></app-tree-viewer>
            <button mat-raised-button (click)="loadTree()" *ngIf="!treeLoading && treeData.length === 0">
              Carica Albero
            </button>
          </div>
        </mat-tab>

        <mat-tab label="Jobs">
          <div class="tab-content">
            <div *ngFor="let job of jobs" class="job-item">
              <mat-icon [style.color]="job.status === 'completed' ? '#4caf50' : job.status === 'failed' ? '#f44336' : '#ff9800'">
                {{ job.status === 'completed' ? 'check_circle' : job.status === 'failed' ? 'error' : 'hourglass_top' }}
              </mat-icon>
              <div class="flex-1">
                <strong>{{ job.type }}</strong>
                <span class="job-time">{{ job.created_at | date:'short' }}</span>
                <div class="job-message">{{ job.message }}</div>
              </div>
              <span class="job-progress">{{ job.progress }}%</span>
            </div>
          </div>
        </mat-tab>
      </mat-tab-group>
    </div>

    <app-loading [loading]="loading" message="Caricamento collezione..."></app-loading>
  `,
  styles: [`
    .subtitle { color: #666; font-size: 14px; word-break: break-all; margin: 4px 0 0; }
    .actions { display: flex; gap: 8px; }
    .tab-content { padding: 16px 0; }
    .entries-table {
      width: 100%;
      border-collapse: collapse;
      th, td { padding: 8px 12px; text-align: left; border-bottom: 1px solid #eee; font-size: 13px; }
      th { font-weight: 500; background: #f5f5f5; }
    }
    .filename { font-weight: 500; max-width: 250px; overflow: hidden; text-overflow: ellipsis; }
    .ext-badge { background: #e3f2fd; color: #1565c0; padding: 2px 8px; border-radius: 4px; font-size: 11px; text-transform: uppercase; }
    .url-cell { max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .url-cell a { color: #666; text-decoration: none; &:hover { color: #3f51b5; } }
    .job-item { display: flex; align-items: center; gap: 12px; padding: 12px 0; border-bottom: 1px solid #eee; }
    .job-time { color: #999; font-size: 12px; margin-left: 8px; }
    .job-message { color: #666; font-size: 13px; }
    .spin { animation: spin 1s linear infinite; }
    @keyframes spin { 100% { transform: rotate(360deg); } }
  `],
})
export class CollectionDetailComponent implements OnInit {
  collection: any = null;
  loading = true;
  entries: any[] = [];
  entriesLoading = false;
  treeData: any[] = [];
  treeLoading = false;
  jobs: any[] = [];
  activeJob: any = null;

  private collectionId = '';

  constructor(
    private route: ActivatedRoute,
    private collectionService: CollectionService,
    private snackBar: MatSnackBar,
    private dialog: MatDialog,
  ) {}

  ngOnInit() {
    this.collectionId = this.route.snapshot.paramMap.get('id') || '';
    this.loadCollection();
  }

  loadCollection() {
    this.loading = true;
    this.collectionService.get(this.collectionId).subscribe({
      next: (col) => {
        this.collection = col;
        this.loading = false;
        this.loadEntries();
        this.loadJobs();
      },
      error: () => { this.loading = false; },
    });
  }

  loadEntries() {
    this.entriesLoading = true;
    this.collectionService.listEntries(this.collectionId, { size: 100 }).subscribe({
      next: (data) => {
        this.entries = data.entries || [];
        this.entriesLoading = false;
      },
      error: () => { this.entriesLoading = false; },
    });
  }

  loadTree() {
    this.treeLoading = true;
    this.collectionService.getTree(this.collectionId).subscribe({
      next: (data) => {
        this.treeData = data.tree || [];
        this.treeLoading = false;
      },
      error: () => { this.treeLoading = false; },
    });
  }

  loadJobs() {
    this.collectionService.listJobs(this.collectionId).subscribe({
      next: (jobs: any[]) => {
        this.jobs = jobs || [];
        this.activeJob = this.jobs.find((j: any) => j.status === 'running');
      },
    });
  }

  runDiscover() {
    this.collectionService.discover(this.collectionId).subscribe({
      next: () => this.snackBar.open('Discovery avviata', 'OK', { duration: 3000 }),
      error: () => this.snackBar.open('Errore avvio discovery', 'OK', { duration: 5000 }),
    });
  }

  runEnrich(level: string) {
    this.collectionService.enrich(this.collectionId, level).subscribe({
      next: () => this.snackBar.open(`Enrichment ${level} avviato`, 'OK', { duration: 3000 }),
    });
  }

  runClassify() {
    this.collectionService.classify(this.collectionId).subscribe({
      next: () => this.snackBar.open('Classificazione avviata', 'OK', { duration: 3000 }),
    });
  }

  exportCsv() {
    this.collectionService.exportCollection(this.collectionId, 'csv').subscribe({
      next: (blob) => {
        // Download handled by browser
        this.snackBar.open('Export avviato', 'OK', { duration: 2000 });
      },
    });
  }

  confirmDelete() {
    const ref = this.dialog.open(ConfirmDialogComponent, {
      data: {
        title: 'Elimina Collezione',
        message: `Eliminare "${this.collection.name}" e tutte le sue URL entries? Questa azione è irreversibile.`,
        confirmText: 'Elimina',
      },
    });
    ref.afterClosed().subscribe(confirmed => {
      if (confirmed) {
        this.collectionService.delete(this.collectionId).subscribe({
          next: () => {
            this.snackBar.open('Collezione eliminata', 'OK', { duration: 3000 });
            window.history.back();
          },
        });
      }
    });
  }

  formatSize(bytes: number): string {
    if (bytes === 0) return '0';
    const units = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return (bytes / Math.pow(1024, i)).toFixed(1) + ' ' + units[i];
  }

  truncateUrl(url: string): string {
    return url.length > 60 ? url.substring(0, 57) + '...' : url;
  }
}
