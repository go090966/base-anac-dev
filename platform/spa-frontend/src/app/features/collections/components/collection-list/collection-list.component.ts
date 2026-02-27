import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { FormsModule } from '@angular/forms';
import { MatTableModule } from '@angular/material/table';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSelectModule } from '@angular/material/select';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatChipsModule } from '@angular/material/chips';
import { LoadingComponent } from '@shared/components/loading/loading.component';
import { CollectionService } from '@core/services/collection.service';

@Component({
  selector: 'app-collection-list',
  standalone: true,
  imports: [
    CommonModule, RouterLink, FormsModule,
    MatTableModule, MatButtonModule, MatIconModule, MatInputModule,
    MatFormFieldModule, MatSelectModule, MatPaginatorModule, MatChipsModule,
    LoadingComponent,
  ],
  template: `
    <div class="page-container">
      <div class="page-header">
        <h1>Collezioni</h1>
        <button mat-raised-button color="primary" routerLink="/collections/new">
          <mat-icon>add</mat-icon> Nuova Collezione
        </button>
      </div>

      <div class="filters flex gap-16 mb-16">
        <mat-form-field appearance="outline" class="flex-1">
          <mat-label>Cerca</mat-label>
          <input matInput [(ngModel)]="searchQuery" (keyup.enter)="loadCollections()" placeholder="Nome o URL...">
          <mat-icon matSuffix>search</mat-icon>
        </mat-form-field>
        <mat-form-field appearance="outline">
          <mat-label>Fonte</mat-label>
          <mat-select [(ngModel)]="sourceFilter" (selectionChange)="loadCollections()">
            <mat-option value="">Tutte</mat-option>
            <mat-option value="cdx">CDX (Archive)</mat-option>
            <mat-option value="live">Live</mat-option>
          </mat-select>
        </mat-form-field>
        <mat-form-field appearance="outline">
          <mat-label>Stato</mat-label>
          <mat-select [(ngModel)]="statusFilter" (selectionChange)="loadCollections()">
            <mat-option value="">Tutti</mat-option>
            <mat-option value="created">Creata</mat-option>
            <mat-option value="discovered">Scoperta</mat-option>
            <mat-option value="enriched">Arricchita</mat-option>
            <mat-option value="ready">Pronta</mat-option>
          </mat-select>
        </mat-form-field>
      </div>

      <app-loading [loading]="loading"></app-loading>

      <table mat-table [dataSource]="collections" class="mat-elevation-z1" *ngIf="!loading">
        <ng-container matColumnDef="name">
          <th mat-header-cell *matHeaderCellDef>Nome</th>
          <td mat-cell *matCellDef="let col">
            <a [routerLink]="['/collections', col.id]" class="col-link">{{ col.name }}</a>
          </td>
        </ng-container>

        <ng-container matColumnDef="source">
          <th mat-header-cell *matHeaderCellDef>Fonte</th>
          <td mat-cell *matCellDef="let col">
            <mat-icon [style.color]="col.source === 'cdx' ? '#ff9800' : '#4caf50'" style="font-size:18px">
              {{ col.source === 'cdx' ? 'archive' : 'language' }}
            </mat-icon>
            {{ col.source | uppercase }}
          </td>
        </ng-container>

        <ng-container matColumnDef="status">
          <th mat-header-cell *matHeaderCellDef>Stato</th>
          <td mat-cell *matCellDef="let col">
            <span class="status-badge" [class]="col.status">{{ col.status }}</span>
          </td>
        </ng-container>

        <ng-container matColumnDef="urls">
          <th mat-header-cell *matHeaderCellDef>URL</th>
          <td mat-cell *matCellDef="let col">{{ col.stats?.total_urls || 0 }}</td>
        </ng-container>

        <ng-container matColumnDef="updated">
          <th mat-header-cell *matHeaderCellDef>Aggiornata</th>
          <td mat-cell *matCellDef="let col">{{ col.updated_at | date:'short' }}</td>
        </ng-container>

        <tr mat-header-row *matHeaderRowDef="displayedColumns"></tr>
        <tr mat-row *matRowDef="let row; columns: displayedColumns;"></tr>
      </table>

      <mat-paginator
        [length]="total"
        [pageSize]="pageSize"
        [pageIndex]="page - 1"
        (page)="onPage($event)"
        [pageSizeOptions]="[10, 20, 50]"
        *ngIf="!loading && total > 0">
      </mat-paginator>
    </div>
  `,
  styles: [`
    .col-link {
      color: #3f51b5;
      text-decoration: none;
      font-weight: 500;
      &:hover { text-decoration: underline; }
    }
  `],
})
export class CollectionListComponent implements OnInit {
  collections: any[] = [];
  loading = true;
  total = 0;
  page = 1;
  pageSize = 20;
  searchQuery = '';
  sourceFilter = '';
  statusFilter = '';
  displayedColumns = ['name', 'source', 'status', 'urls', 'updated'];

  constructor(private collectionService: CollectionService) {}

  ngOnInit() {
    this.loadCollections();
  }

  loadCollections() {
    this.loading = true;
    this.collectionService.list({
      q: this.searchQuery || undefined,
      source: this.sourceFilter || undefined,
      status: this.statusFilter || undefined,
      page: this.page,
      size: this.pageSize,
    }).subscribe({
      next: (data) => {
        this.collections = data.collections || [];
        this.total = data.total || 0;
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }

  onPage(event: PageEvent) {
    this.page = event.pageIndex + 1;
    this.pageSize = event.pageSize;
    this.loadCollections();
  }
}
