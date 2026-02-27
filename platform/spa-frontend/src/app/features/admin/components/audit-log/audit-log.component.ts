import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatTableModule } from '@angular/material/table';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatSelectModule } from '@angular/material/select';
import { AdminService } from '@core/services/admin.service';
import { LoadingComponent } from '@shared/components/loading/loading.component';

@Component({
  selector: 'app-audit-log',
  standalone: true,
  imports: [
    CommonModule, FormsModule,
    MatCardModule, MatTableModule, MatPaginatorModule,
    MatInputModule, MatFormFieldModule, MatIconModule, MatSelectModule,
    LoadingComponent,
  ],
  template: `
    <div class="page-container">
      <h1>Audit Log</h1>

      <div class="filters-row">
        <mat-form-field appearance="outline">
          <mat-label>Azione</mat-label>
          <mat-select [(ngModel)]="filterAction" (ngModelChange)="load()">
            <mat-option value="">Tutte</mat-option>
            <mat-option value="create">Creazione</mat-option>
            <mat-option value="update">Modifica</mat-option>
            <mat-option value="delete">Eliminazione</mat-option>
            <mat-option value="discover">Discovery</mat-option>
            <mat-option value="enrich">Enrichment</mat-option>
            <mat-option value="classify">Classificazione</mat-option>
          </mat-select>
        </mat-form-field>
      </div>

      <app-loading [loading]="loading"></app-loading>

      <table mat-table [dataSource]="entries" *ngIf="!loading && entries.length > 0" class="full-width">
        <ng-container matColumnDef="timestamp">
          <th mat-header-cell *matHeaderCellDef>Data/Ora</th>
          <td mat-cell *matCellDef="let e">{{ e.timestamp | date:'medium' }}</td>
        </ng-container>

        <ng-container matColumnDef="action">
          <th mat-header-cell *matHeaderCellDef>Azione</th>
          <td mat-cell *matCellDef="let e">
            <span class="action-badge" [class]="e.action">{{ e.action }}</span>
          </td>
        </ng-container>

        <ng-container matColumnDef="entity_type">
          <th mat-header-cell *matHeaderCellDef>Entità</th>
          <td mat-cell *matCellDef="let e">{{ e.entity_type }}</td>
        </ng-container>

        <ng-container matColumnDef="entity_id">
          <th mat-header-cell *matHeaderCellDef>ID</th>
          <td mat-cell *matCellDef="let e" class="id-cell">{{ e.entity_id | slice:0:12 }}...</td>
        </ng-container>

        <ng-container matColumnDef="details">
          <th mat-header-cell *matHeaderCellDef>Dettagli</th>
          <td mat-cell *matCellDef="let e" class="details-cell">{{ e.details | json }}</td>
        </ng-container>

        <tr mat-header-row *matHeaderRowDef="displayedColumns"></tr>
        <tr mat-row *matRowDef="let row; columns: displayedColumns"></tr>
      </table>

      <mat-paginator *ngIf="total > pageSize"
        [length]="total"
        [pageSize]="pageSize"
        [pageSizeOptions]="[25, 50, 100]"
        (page)="onPage($event)">
      </mat-paginator>
    </div>
  `,
  styles: [`
    .filters-row { display: flex; gap: 12px; margin-bottom: 8px; }
    .full-width { width: 100%; }
    .action-badge {
      padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600;
      &.create { background: #e8f5e9; color: #2e7d32; }
      &.update { background: #e3f2fd; color: #1565c0; }
      &.delete { background: #ffebee; color: #c62828; }
      &.discover, &.enrich, &.classify { background: #fff3e0; color: #e65100; }
    }
    .id-cell { font-family: monospace; font-size: 12px; color: #666; }
    .details-cell { font-size: 11px; color: #999; max-width: 300px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  `],
})
export class AuditLogComponent implements OnInit {
  entries: any[] = [];
  total = 0;
  loading = false;
  filterAction = '';
  pageSize = 25;
  pageIndex = 0;
  displayedColumns = ['timestamp', 'action', 'entity_type', 'entity_id', 'details'];

  constructor(private adminService: AdminService) {}

  ngOnInit() { this.load(); }

  load() {
    this.loading = true;
    this.adminService.getAuditLog(this.pageIndex * this.pageSize, this.pageSize, this.filterAction).subscribe({
      next: (res: any) => {
        this.entries = res.entries || [];
        this.total = res.total || this.entries.length;
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }

  onPage(event: PageEvent) {
    this.pageSize = event.pageSize;
    this.pageIndex = event.pageIndex;
    this.load();
  }
}
