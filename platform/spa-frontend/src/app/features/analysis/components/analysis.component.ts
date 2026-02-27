import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTabsModule } from '@angular/material/tabs';
import { MatProgressBarModule } from '@angular/material/progress-bar';
import { MatListModule } from '@angular/material/list';
import { LoadingComponent } from '@shared/components/loading/loading.component';
import { StatsCardComponent } from '@shared/components/stats-card/stats-card.component';
import { AnalysisService } from '@core/services/analysis.service';
import { CollectionService } from '@core/services/collection.service';

@Component({
  selector: 'app-analysis',
  standalone: true,
  imports: [
    CommonModule, RouterLink,
    MatCardModule, MatButtonModule, MatIconModule, MatTabsModule,
    MatProgressBarModule, MatListModule,
    LoadingComponent, StatsCardComponent,
  ],
  template: `
    <div class="page-container" *ngIf="collection">
      <div class="page-header">
        <div>
          <h1>Analisi: {{ collection.name }}</h1>
          <a [routerLink]="['/collections', collectionId]" class="back-link">&larr; Torna alla collezione</a>
        </div>
      </div>

      <mat-tab-group>
        <!-- Compliance Tab -->
        <mat-tab label="Compliance d.lgs. 33/2013">
          <div class="tab-content">
            <button mat-raised-button color="primary" (click)="runCompliance()" [disabled]="complianceLoading" *ngIf="!complianceResult">
              Avvia Analisi Compliance
            </button>
            <app-loading [loading]="complianceLoading" message="Analisi compliance in corso..."></app-loading>

            <div *ngIf="complianceResult" class="compliance-result">
              <div class="score-header">
                <div class="score-circle" [class.good]="complianceResult.coverage_pct >= 70"
                     [class.medium]="complianceResult.coverage_pct >= 40 && complianceResult.coverage_pct < 70"
                     [class.bad]="complianceResult.coverage_pct < 40">
                  {{ complianceResult.coverage_pct | number:'1.0-0' }}%
                </div>
                <div>
                  <h2>Copertura Sezioni Obbligatorie</h2>
                  <p>{{ complianceResult.found_count }} / {{ complianceResult.required_count }} sezioni trovate</p>
                </div>
              </div>

              <div class="sections-grid">
                <div *ngFor="let sec of complianceResult.sections" class="section-item" [class.found]="sec.found" [class.missing]="!sec.found">
                  <mat-icon>{{ sec.found ? 'check_circle' : 'cancel' }}</mat-icon>
                  <span>{{ sec.name }}</span>
                  <small *ngIf="sec.count">({{ sec.count }} documenti)</small>
                </div>
              </div>
            </div>
          </div>
        </mat-tab>

        <!-- Bilancio Analysis Tab -->
        <mat-tab label="Bilancio">
          <div class="tab-content">
            <button mat-raised-button color="primary" (click)="runBilancio()" [disabled]="bilancioLoading" *ngIf="!bilancioResult">
              Avvia Analisi Bilancio
            </button>
            <app-loading [loading]="bilancioLoading" message="Analisi bilancio in corso..."></app-loading>

            <div *ngIf="bilancioResult">
              <div class="stat-row">
                <app-stats-card icon="description" [value]="bilancioResult.total_docs" label="Documenti Bilancio" iconBg="#009688"></app-stats-card>
                <app-stats-card icon="date_range" [value]="bilancioResult.years_covered" label="Anni Coperti" iconBg="#ff9800"></app-stats-card>
              </div>

              <h3>Anni Trovati</h3>
              <div class="years-grid">
                <span *ngFor="let year of bilancioResult.years" class="year-badge">{{ year }}</span>
              </div>

              <h3 *ngIf="bilancioResult.completeness">Completezza su 5 Anni</h3>
              <mat-progress-bar *ngIf="bilancioResult.completeness" mode="determinate" [value]="bilancioResult.completeness"></mat-progress-bar>
              <p *ngIf="bilancioResult.completeness">{{ bilancioResult.completeness | number:'1.0-0' }}% completo</p>
            </div>
          </div>
        </mat-tab>

        <!-- Schema Eval Tab -->
        <mat-tab label="Schema Qualità">
          <div class="tab-content">
            <button mat-raised-button color="primary" (click)="runSchemaEval()" [disabled]="schemaLoading" *ngIf="!schemaResult">
              Avvia Valutazione Schema
            </button>
            <app-loading [loading]="schemaLoading" message="Valutazione schema in corso..."></app-loading>

            <div *ngIf="schemaResult">
              <div class="score-header">
                <div class="score-circle"
                     [class.good]="schemaResult.total_score >= 70"
                     [class.medium]="schemaResult.total_score >= 40 && schemaResult.total_score < 70"
                     [class.bad]="schemaResult.total_score < 40">
                  {{ schemaResult.total_score | number:'1.0-0' }}
                </div>
                <div>
                  <h2>Punteggio Qualità</h2>
                  <p>su 100 punti</p>
                </div>
              </div>

              <div class="checks-list">
                <div *ngFor="let check of schemaResult.checks" class="check-item">
                  <div class="check-header">
                    <strong>{{ check.name }}</strong>
                    <span class="check-score">{{ check.score }} / {{ check.max_score }}</span>
                  </div>
                  <mat-progress-bar mode="determinate" [value]="(check.score / check.max_score) * 100"></mat-progress-bar>
                  <p class="check-detail">{{ check.detail }}</p>
                </div>
              </div>
            </div>
          </div>
        </mat-tab>

        <!-- AI Summary Tab -->
        <mat-tab label="Riepilogo AI">
          <div class="tab-content">
            <button mat-raised-button color="primary" (click)="runAiSummary()" [disabled]="aiLoading" *ngIf="!aiSummary">
              <mat-icon>auto_awesome</mat-icon> Genera Riepilogo AI
            </button>
            <app-loading [loading]="aiLoading" message="Generazione riepilogo con AI..."></app-loading>

            <mat-card *ngIf="aiSummary" class="ai-summary">
              <mat-card-content>
                <div [innerHTML]="aiSummary"></div>
              </mat-card-content>
            </mat-card>
          </div>
        </mat-tab>
      </mat-tab-group>
    </div>

    <app-loading [loading]="!collection" message="Caricamento..."></app-loading>
  `,
  styles: [`
    .back-link { color: #666; font-size: 14px; text-decoration: none; &:hover { color: #3f51b5; } }
    .tab-content { padding: 24px 0; }
    .score-header { display: flex; align-items: center; gap: 24px; margin-bottom: 24px; }
    .score-circle {
      width: 80px; height: 80px; border-radius: 50%; display: flex; align-items: center; justify-content: center;
      font-size: 24px; font-weight: 700; color: #fff;
      &.good { background: #4caf50; }
      &.medium { background: #ff9800; }
      &.bad { background: #f44336; }
    }
    .sections-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 8px; }
    .section-item {
      display: flex; align-items: center; gap: 8px; padding: 8px 12px; border-radius: 6px;
      &.found { background: #e8f5e9; mat-icon { color: #4caf50; } }
      &.missing { background: #ffebee; mat-icon { color: #f44336; } }
      small { color: #999; margin-left: auto; }
    }
    .years-grid { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px; }
    .year-badge { background: #e3f2fd; color: #1565c0; padding: 4px 12px; border-radius: 12px; font-weight: 500; }
    .checks-list { display: flex; flex-direction: column; gap: 16px; }
    .check-header { display: flex; justify-content: space-between; margin-bottom: 4px; }
    .check-score { color: #3f51b5; font-weight: 500; }
    .check-detail { font-size: 13px; color: #666; margin: 4px 0 0; }
    .ai-summary { white-space: pre-wrap; line-height: 1.6; }
  `],
})
export class AnalysisComponent implements OnInit {
  collectionId = '';
  collection: any = null;

  complianceResult: any = null;
  complianceLoading = false;
  bilancioResult: any = null;
  bilancioLoading = false;
  schemaResult: any = null;
  schemaLoading = false;
  aiSummary: string | null = null;
  aiLoading = false;

  constructor(
    private route: ActivatedRoute,
    private analysisService: AnalysisService,
    private collectionService: CollectionService,
  ) {}

  ngOnInit() {
    this.collectionId = this.route.snapshot.paramMap.get('collectionId') || '';
    this.collectionService.get(this.collectionId).subscribe({
      next: (col) => { this.collection = col; },
    });
  }

  runCompliance() {
    this.complianceLoading = true;
    this.analysisService.compliance(this.collectionId).subscribe({
      next: (res) => { this.complianceResult = res; this.complianceLoading = false; },
      error: () => { this.complianceLoading = false; },
    });
  }

  runBilancio() {
    this.bilancioLoading = true;
    this.analysisService.bilancio(this.collectionId).subscribe({
      next: (res) => { this.bilancioResult = res; this.bilancioLoading = false; },
      error: () => { this.bilancioLoading = false; },
    });
  }

  runSchemaEval() {
    this.schemaLoading = true;
    this.analysisService.schemaEval(this.collectionId).subscribe({
      next: (res) => { this.schemaResult = res; this.schemaLoading = false; },
      error: () => { this.schemaLoading = false; },
    });
  }

  runAiSummary() {
    this.aiLoading = true;
    this.analysisService.aiSummary(this.collectionId).subscribe({
      next: (res: any) => { this.aiSummary = res.summary || res.text || 'Nessun riepilogo generato.'; this.aiLoading = false; },
      error: () => { this.aiLoading = false; },
    });
  }
}
