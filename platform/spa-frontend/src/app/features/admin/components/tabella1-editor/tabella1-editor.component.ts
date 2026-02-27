import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatDialog, MatDialogModule } from '@angular/material/dialog';
import { AdminService } from '@core/services/admin.service';
import { LoadingComponent } from '@shared/components/loading/loading.component';

@Component({
  selector: 'app-tabella1-editor',
  standalone: true,
  imports: [
    CommonModule, FormsModule,
    MatCardModule, MatInputModule, MatFormFieldModule, MatButtonModule,
    MatIconModule, MatTableModule, MatSnackBarModule, MatDialogModule,
    LoadingComponent,
  ],
  template: `
    <div class="page-container">
      <div class="page-header">
        <h1>Tabella 1 - d.lgs. 33/2013</h1>
        <button mat-raised-button color="primary" (click)="addSection()">
          <mat-icon>add</mat-icon> Aggiungi Sezione
        </button>
      </div>

      <app-loading [loading]="loading"></app-loading>

      <mat-form-field appearance="outline" class="full-width" *ngIf="!loading">
        <mat-label>Cerca sezione...</mat-label>
        <input matInput [(ngModel)]="filterText" (ngModelChange)="applyFilter()">
        <mat-icon matSuffix>search</mat-icon>
      </mat-form-field>

      <table mat-table [dataSource]="filteredSections" class="full-width" *ngIf="!loading">
        <ng-container matColumnDef="level">
          <th mat-header-cell *matHeaderCellDef>Livello</th>
          <td mat-cell *matCellDef="let s">
            <span class="level-badge" [class]="'l' + s.level">L{{ s.level }}</span>
          </td>
        </ng-container>

        <ng-container matColumnDef="code">
          <th mat-header-cell *matHeaderCellDef>Codice</th>
          <td mat-cell *matCellDef="let s">{{ s.code }}</td>
        </ng-container>

        <ng-container matColumnDef="name">
          <th mat-header-cell *matHeaderCellDef>Nome Sezione</th>
          <td mat-cell *matCellDef="let s" class="name-cell">
            <span [style.paddingLeft.px]="(s.level - 1) * 16">{{ s.name }}</span>
          </td>
        </ng-container>

        <ng-container matColumnDef="required">
          <th mat-header-cell *matHeaderCellDef>Obbligatoria</th>
          <td mat-cell *matCellDef="let s">
            <mat-icon [style.color]="s.required ? '#4caf50' : '#ccc'">{{ s.required ? 'check' : 'remove' }}</mat-icon>
          </td>
        </ng-container>

        <ng-container matColumnDef="keywords">
          <th mat-header-cell *matHeaderCellDef>Keywords</th>
          <td mat-cell *matCellDef="let s" class="keywords-cell">
            {{ s.keywords?.join(', ') || '—' }}
          </td>
        </ng-container>

        <ng-container matColumnDef="actions">
          <th mat-header-cell *matHeaderCellDef></th>
          <td mat-cell *matCellDef="let s">
            <button mat-icon-button (click)="editSection(s)">
              <mat-icon>edit</mat-icon>
            </button>
            <button mat-icon-button color="warn" (click)="deleteSection(s)">
              <mat-icon>delete</mat-icon>
            </button>
          </td>
        </ng-container>

        <tr mat-header-row *matHeaderRowDef="displayedColumns"></tr>
        <tr mat-row *matRowDef="let row; columns: displayedColumns"></tr>
      </table>
    </div>
  `,
  styles: [`
    .full-width { width: 100%; }
    .level-badge {
      padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600;
      &.l1 { background: #e3f2fd; color: #1565c0; }
      &.l2 { background: #f3e5f5; color: #7b1fa2; }
      &.l3 { background: #e8f5e9; color: #2e7d32; }
    }
    .name-cell { max-width: 300px; }
    .keywords-cell { font-size: 12px; color: #666; max-width: 200px; overflow: hidden; text-overflow: ellipsis; }
  `],
})
export class Tabella1EditorComponent implements OnInit {
  sections: any[] = [];
  filteredSections: any[] = [];
  filterText = '';
  loading = false;
  displayedColumns = ['level', 'code', 'name', 'required', 'keywords', 'actions'];

  constructor(
    private adminService: AdminService,
    private snackBar: MatSnackBar,
  ) {}

  ngOnInit() { this.loadSections(); }

  loadSections() {
    this.loading = true;
    this.adminService.getTabella1().subscribe({
      next: (res: any) => {
        this.sections = res.sections || res || [];
        this.applyFilter();
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }

  applyFilter() {
    const f = this.filterText.toLowerCase();
    this.filteredSections = f
      ? this.sections.filter(s => s.name?.toLowerCase().includes(f) || s.code?.toLowerCase().includes(f))
      : [...this.sections];
  }

  addSection() {
    // In a real app, open a dialog form. Simplified:
    const name = prompt('Nome sezione:');
    if (!name) return;
    const code = prompt('Codice (es. 1.1):') || '';
    const level = (code.split('.').length) || 1;
    this.adminService.createTabella1Section({ name, code, level, required: true, keywords: [] }).subscribe({
      next: () => { this.snackBar.open('Sezione aggiunta', 'OK', { duration: 3000 }); this.loadSections(); },
    });
  }

  editSection(s: any) {
    const name = prompt('Nome sezione:', s.name);
    if (!name) return;
    this.adminService.updateTabella1Section(s.id, { ...s, name }).subscribe({
      next: () => { this.snackBar.open('Sezione aggiornata', 'OK', { duration: 3000 }); this.loadSections(); },
    });
  }

  deleteSection(s: any) {
    if (!confirm(`Eliminare "${s.name}"?`)) return;
    this.adminService.deleteTabella1Section(s.id).subscribe({
      next: () => { this.snackBar.open('Sezione eliminata', 'OK', { duration: 3000 }); this.loadSections(); },
    });
  }
}
