import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatChipsModule } from '@angular/material/chips';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatSelectModule } from '@angular/material/select';
import { RouterLink } from '@angular/router';
import { LoadingComponent } from '@shared/components/loading/loading.component';
import { SearchService } from '@core/services/search.service';

@Component({
  selector: 'app-search',
  standalone: true,
  imports: [
    CommonModule, FormsModule, RouterLink,
    MatCardModule, MatInputModule, MatFormFieldModule, MatButtonModule,
    MatIconModule, MatChipsModule, MatPaginatorModule, MatSelectModule,
    LoadingComponent,
  ],
  template: `
    <div class="page-container">
      <h1>Ricerca Globale</h1>

      <mat-card class="search-box">
        <mat-card-content>
          <div class="search-row">
            <mat-form-field appearance="outline" class="flex-1">
              <mat-label>Cerca URL, file, contenuti...</mat-label>
              <input matInput [(ngModel)]="query" (keydown.enter)="search()" placeholder="Inserisci termini di ricerca">
              <mat-icon matSuffix>search</mat-icon>
            </mat-form-field>
            <button mat-raised-button color="primary" (click)="search()" [disabled]="loading">Cerca</button>
          </div>
          <div class="filters-row">
            <mat-form-field appearance="outline">
              <mat-label>Tipo File</mat-label>
              <mat-select [(ngModel)]="filterExtension">
                <mat-option [value]="''">Tutti</mat-option>
                <mat-option *ngFor="let ext of availableExtensions" [value]="ext">{{ ext }}</mat-option>
              </mat-select>
            </mat-form-field>
            <mat-form-field appearance="outline">
              <mat-label>Ordinamento</mat-label>
              <mat-select [(ngModel)]="sortField">
                <mat-option value="">Rilevanza</mat-option>
                <mat-option value="timestamp:desc">Data (recenti)</mat-option>
                <mat-option value="timestamp:asc">Data (vecchi)</mat-option>
                <mat-option value="file_metadata.file_size:desc">Dimensione</mat-option>
              </mat-select>
            </mat-form-field>
          </div>
        </mat-card-content>
      </mat-card>

      <!-- Suggestions -->
      <div class="suggestions" *ngIf="suggestions.length > 0 && results.length === 0">
        <span>Suggerimenti: </span>
        <mat-chip-set>
          <mat-chip *ngFor="let s of suggestions" (click)="query = s; search()">{{ s }}</mat-chip>
        </mat-chip-set>
      </div>

      <app-loading [loading]="loading"></app-loading>

      <!-- Aggregations -->
      <div class="agg-row" *ngIf="aggExtensions.length > 0">
        <strong>Tipo:</strong>
        <mat-chip-set>
          <mat-chip *ngFor="let agg of aggExtensions" (click)="filterExtension = agg.key; search()" [highlighted]="filterExtension === agg.key">
            {{ agg.key }} ({{ agg.count }})
          </mat-chip>
        </mat-chip-set>
      </div>

      <!-- Results -->
      <div class="results-info" *ngIf="totalResults > 0">
        {{ totalResults }} risultati trovati
      </div>

      <mat-card *ngFor="let entry of results" class="result-card">
        <mat-card-content>
          <div class="result-header">
            <span class="ext-badge">{{ entry.extension || '?' }}</span>
            <a class="result-title" [href]="entry.archive_url || entry.original_url" target="_blank" rel="noopener">
              {{ entry.filename || entry.original_url }}
            </a>
          </div>
          <div class="result-meta">
            <span *ngIf="entry.collection_id">
              <a [routerLink]="['/collections', entry.collection_id]">Collezione</a> ·
            </span>
            <span *ngIf="entry.structure_metadata?.at_section_l1">
              {{ entry.structure_metadata.at_section_l1 }}
              <span *ngIf="entry.structure_metadata?.at_section_l2"> / {{ entry.structure_metadata.at_section_l2 }}</span> ·
            </span>
            <span *ngIf="entry.file_metadata?.file_size">
              {{ formatSize(entry.file_metadata.file_size) }} ·
            </span>
            <span class="url-text">{{ entry.original_url }}</span>
          </div>
        </mat-card-content>
      </mat-card>

      <mat-paginator *ngIf="totalResults > pageSize"
        [length]="totalResults"
        [pageSize]="pageSize"
        [pageSizeOptions]="[20, 50, 100]"
        (page)="onPage($event)">
      </mat-paginator>

      <div *ngIf="!loading && searched && results.length === 0" class="empty-state">
        <mat-icon>search_off</mat-icon>
        <h3>Nessun risultato</h3>
        <p>Prova con termini diversi o filtri meno restrittivi</p>
      </div>
    </div>
  `,
  styles: [`
    .search-row { display: flex; gap: 12px; align-items: center; }
    .filters-row { display: flex; gap: 12px; }
    .flex-1 { flex: 1; }
    .suggestions { margin: 12px 0; display: flex; align-items: center; gap: 8px; }
    .agg-row { display: flex; align-items: center; gap: 8px; margin: 12px 0; }
    .results-info { color: #666; margin: 12px 0; font-size: 14px; }
    .result-card { margin-bottom: 8px; cursor: default; }
    .result-header { display: flex; align-items: center; gap: 8px; }
    .ext-badge { background: #e3f2fd; color: #1565c0; padding: 2px 8px; border-radius: 4px; font-size: 11px; text-transform: uppercase; }
    .result-title { font-weight: 500; color: #1a0dab; text-decoration: none; &:hover { text-decoration: underline; } }
    .result-meta { font-size: 12px; color: #666; margin-top: 4px; }
    .result-meta a { color: #3f51b5; text-decoration: none; }
    .url-text { color: #999; word-break: break-all; }
    .empty-state { text-align: center; padding: 48px; color: #999; mat-icon { font-size: 64px; width: 64px; height: 64px; } }
  `],
})
export class SearchComponent {
  query = '';
  filterExtension = '';
  sortField = '';
  loading = false;
  searched = false;

  results: any[] = [];
  totalResults = 0;
  suggestions: string[] = [];
  aggExtensions: { key: string; count: number }[] = [];
  availableExtensions = ['pdf', 'doc', 'docx', 'xls', 'xlsx', 'csv', 'xml', 'json', 'html'];

  pageSize = 20;
  pageIndex = 0;

  constructor(private searchService: SearchService) {}

  search() {
    if (!this.query.trim()) return;
    this.loading = true;
    this.searched = true;

    const filters: any = {};
    if (this.filterExtension) filters.extension = this.filterExtension;

    let sort: string | undefined;
    if (this.sortField) sort = this.sortField;

    this.searchService.searchEntries({
      q: this.query,
      extension: this.filterExtension || undefined,
      page: this.pageIndex,
      size: this.pageSize,
    }).subscribe({
      next: (res: any) => {
        this.results = res.entries || [];
        this.totalResults = res.total || 0;
        this.aggExtensions = res.aggregations?.extension || [];
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });

    // Get suggestions if first page
    if (this.pageIndex === 0) {
      this.searchService.suggest(this.query).subscribe({
        next: (res: any) => { this.suggestions = res.suggestions || []; },
      });
    }
  }

  onPage(event: PageEvent) {
    this.pageSize = event.pageSize;
    this.pageIndex = event.pageIndex;
    this.search();
  }

  formatSize(bytes: number): string {
    if (!bytes) return '';
    const units = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return (bytes / Math.pow(1024, i)).toFixed(1) + ' ' + units[i];
  }
}
