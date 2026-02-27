import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { AdminService } from '@core/services/admin.service';
import { LoadingComponent } from '@shared/components/loading/loading.component';

@Component({
  selector: 'app-templates',
  standalone: true,
  imports: [CommonModule, MatCardModule, MatButtonModule, MatIconModule, MatSnackBarModule, LoadingComponent],
  template: `
    <div class="page-container">
      <div class="page-header">
        <h1>Template Collezioni</h1>
        <button mat-raised-button color="primary">
          <mat-icon>add</mat-icon> Nuovo Template
        </button>
      </div>

      <app-loading [loading]="loading"></app-loading>

      <div class="templates-grid" *ngIf="!loading">
        <mat-card *ngFor="let tpl of templates" class="template-card">
          <mat-card-header>
            <mat-icon mat-card-avatar>description</mat-icon>
            <mat-card-title>{{ tpl.name }}</mat-card-title>
            <mat-card-subtitle>{{ tpl.source }} · {{ tpl.file_types?.length || 0 }} tipi file</mat-card-subtitle>
          </mat-card-header>
          <mat-card-content>
            <p *ngIf="tpl.description">{{ tpl.description }}</p>
            <div class="tpl-meta">
              <span *ngIf="tpl.url_limit">Limite URL: {{ tpl.url_limit }}</span>
              <span *ngIf="tpl.file_types">File: {{ tpl.file_types.join(', ') }}</span>
            </div>
          </mat-card-content>
          <mat-card-actions>
            <button mat-button color="primary">
              <mat-icon>content_copy</mat-icon> Usa Template
            </button>
            <button mat-button color="warn">
              <mat-icon>delete</mat-icon> Elimina
            </button>
          </mat-card-actions>
        </mat-card>

        <mat-card class="template-card empty-template" *ngIf="templates.length === 0">
          <mat-card-content class="empty-state">
            <mat-icon>description</mat-icon>
            <h3>Nessun template</h3>
            <p>Crea un template per velocizzare la creazione di nuove collezioni</p>
          </mat-card-content>
        </mat-card>
      </div>
    </div>
  `,
  styles: [`
    .templates-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 16px; }
    .template-card { }
    .tpl-meta { font-size: 13px; color: #666; display: flex; flex-direction: column; gap: 2px; }
    .empty-template { border: 2px dashed #ccc; }
    .empty-state { text-align: center; padding: 32px; color: #999; mat-icon { font-size: 48px; width: 48px; height: 48px; } }
  `],
})
export class TemplatesComponent implements OnInit {
  templates: any[] = [];
  loading = false;

  constructor(private adminService: AdminService, private snackBar: MatSnackBar) {}

  ngOnInit() { this.loadTemplates(); }

  loadTemplates() {
    this.loading = true;
    this.adminService.getTemplates().subscribe({
      next: (res: any) => {
        this.templates = res.templates || res || [];
        this.loading = false;
      },
      error: () => { this.loading = false; },
    });
  }
}
