import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule, ReactiveFormsModule, FormBuilder, FormGroup } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { AdminService } from '@core/services/admin.service';
import { LoadingComponent } from '@shared/components/loading/loading.component';

@Component({
  selector: 'app-config-panel',
  standalone: true,
  imports: [
    CommonModule, FormsModule, ReactiveFormsModule,
    MatCardModule, MatInputModule, MatFormFieldModule, MatButtonModule,
    MatIconModule, MatSlideToggleModule, MatSnackBarModule,
    LoadingComponent,
  ],
  template: `
    <div class="page-container" style="max-width: 700px;">
      <h1>Configurazione Piattaforma</h1>

      <app-loading [loading]="loading"></app-loading>

      <form *ngIf="form" [formGroup]="form" (ngSubmit)="save()">
        <mat-card class="config-section">
          <mat-card-header><mat-card-title>CDX / Wayback Machine</mat-card-title></mat-card-header>
          <mat-card-content>
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>CDX API URL</mat-label>
              <input matInput formControlName="cdx_api_url">
            </mat-form-field>
            <mat-form-field appearance="outline">
              <mat-label>Rate Limit (req/min)</mat-label>
              <input matInput type="number" formControlName="cdx_rate_limit">
            </mat-form-field>
          </mat-card-content>
        </mat-card>

        <mat-card class="config-section">
          <mat-card-header><mat-card-title>Enrichment</mat-card-title></mat-card-header>
          <mat-card-content>
            <mat-form-field appearance="outline">
              <mat-label>HTTP Timeout (s)</mat-label>
              <input matInput type="number" formControlName="http_timeout">
            </mat-form-field>
            <mat-form-field appearance="outline">
              <mat-label>Max File Size (MB)</mat-label>
              <input matInput type="number" formControlName="max_file_size_mb">
            </mat-form-field>
            <mat-slide-toggle formControlName="parse_content">Abilita parsing contenuto file</mat-slide-toggle>
          </mat-card-content>
        </mat-card>

        <mat-card class="config-section">
          <mat-card-header><mat-card-title>AI / LLM</mat-card-title></mat-card-header>
          <mat-card-content>
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Modello LLM</mat-label>
              <input matInput formControlName="llm_model">
            </mat-form-field>
            <mat-form-field appearance="outline" class="full-width">
              <mat-label>Groq API Key</mat-label>
              <input matInput type="password" formControlName="groq_api_key">
            </mat-form-field>
            <mat-slide-toggle formControlName="ai_enabled">Abilita funzionalità AI</mat-slide-toggle>
          </mat-card-content>
        </mat-card>

        <mat-card class="config-section">
          <mat-card-header><mat-card-title>Crawling</mat-card-title></mat-card-header>
          <mat-card-content>
            <mat-form-field appearance="outline">
              <mat-label>Max Depth</mat-label>
              <input matInput type="number" formControlName="crawl_max_depth">
            </mat-form-field>
            <mat-form-field appearance="outline">
              <mat-label>Max Pages</mat-label>
              <input matInput type="number" formControlName="crawl_max_pages">
            </mat-form-field>
          </mat-card-content>
        </mat-card>

        <div class="form-actions">
          <button mat-raised-button color="primary" type="submit" [disabled]="saving">
            {{ saving ? 'Salvataggio...' : 'Salva Configurazione' }}
          </button>
        </div>
      </form>
    </div>
  `,
  styles: [`
    .config-section { margin-bottom: 16px; }
    .full-width { width: 100%; }
    mat-form-field { margin-right: 12px; }
    mat-slide-toggle { display: block; margin: 12px 0; }
    .form-actions { display: flex; justify-content: flex-end; margin-top: 16px; }
  `],
})
export class ConfigPanelComponent implements OnInit {
  form: FormGroup | null = null;
  loading = false;
  saving = false;

  constructor(
    private fb: FormBuilder,
    private adminService: AdminService,
    private snackBar: MatSnackBar,
  ) {}

  ngOnInit() { this.loadConfig(); }

  loadConfig() {
    this.loading = true;
    this.adminService.getConfig().subscribe({
      next: (config: any) => {
        this.form = this.fb.group({
          cdx_api_url: [config.cdx_api_url || 'https://web.archive.org/cdx/search/cdx'],
          cdx_rate_limit: [config.cdx_rate_limit || 12],
          http_timeout: [config.http_timeout || 30],
          max_file_size_mb: [config.max_file_size_mb || 50],
          parse_content: [config.parse_content !== false],
          llm_model: [config.llm_model || 'llama3'],
          groq_api_key: [config.groq_api_key || ''],
          ai_enabled: [config.ai_enabled !== false],
          crawl_max_depth: [config.crawl_max_depth || 3],
          crawl_max_pages: [config.crawl_max_pages || 200],
        });
        this.loading = false;
      },
      error: () => {
        // Init with defaults
        this.form = this.fb.group({
          cdx_api_url: ['https://web.archive.org/cdx/search/cdx'],
          cdx_rate_limit: [12], http_timeout: [30], max_file_size_mb: [50],
          parse_content: [true], llm_model: ['llama3'], groq_api_key: [''],
          ai_enabled: [true], crawl_max_depth: [3], crawl_max_pages: [200],
        });
        this.loading = false;
      },
    });
  }

  save() {
    if (!this.form) return;
    this.saving = true;
    this.adminService.updateConfig(this.form.value).subscribe({
      next: () => {
        this.snackBar.open('Configurazione salvata', 'OK', { duration: 3000 });
        this.saving = false;
      },
      error: () => {
        this.snackBar.open('Errore nel salvataggio', 'OK', { duration: 5000 });
        this.saving = false;
      },
    });
  }
}
