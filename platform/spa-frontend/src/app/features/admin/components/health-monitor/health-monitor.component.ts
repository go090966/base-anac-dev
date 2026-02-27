import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { AdminService } from '@core/services/admin.service';

interface ServiceStatus {
  name: string;
  status: 'healthy' | 'unhealthy' | 'unknown';
  url: string;
  latency?: number;
}

@Component({
  selector: 'app-health-monitor',
  standalone: true,
  imports: [CommonModule, MatCardModule, MatIconModule, MatButtonModule, MatProgressSpinnerModule],
  template: `
    <div class="page-container">
      <div class="page-header">
        <h1>Stato Servizi</h1>
        <button mat-raised-button (click)="refresh()">
          <mat-icon>refresh</mat-icon> Aggiorna
        </button>
      </div>

      <div class="services-grid">
        <mat-card *ngFor="let svc of services" class="service-card" [class]="svc.status">
          <mat-card-content>
            <div class="svc-header">
              <mat-icon [style.color]="svc.status === 'healthy' ? '#4caf50' : svc.status === 'unhealthy' ? '#f44336' : '#ff9800'">
                {{ svc.status === 'healthy' ? 'check_circle' : svc.status === 'unhealthy' ? 'error' : 'help' }}
              </mat-icon>
              <div>
                <strong>{{ svc.name }}</strong>
                <small class="svc-url">{{ svc.url }}</small>
              </div>
            </div>
            <div class="svc-status">
              <span class="status-badge" [class]="svc.status">{{ svc.status }}</span>
              <span *ngIf="svc.latency" class="latency">{{ svc.latency }}ms</span>
            </div>
          </mat-card-content>
        </mat-card>
      </div>

      <div *ngIf="loading" class="loading-center">
        <mat-spinner diameter="40"></mat-spinner>
      </div>
    </div>
  `,
  styles: [`
    .services-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 12px; }
    .service-card { border-left: 4px solid #ccc;
      &.healthy { border-left-color: #4caf50; }
      &.unhealthy { border-left-color: #f44336; }
      &.unknown { border-left-color: #ff9800; }
    }
    .svc-header { display: flex; gap: 8px; align-items: center; margin-bottom: 8px; }
    .svc-url { display: block; font-size: 11px; color: #999; }
    .svc-status { display: flex; justify-content: space-between; align-items: center; }
    .latency { font-size: 12px; color: #666; }
    .loading-center { display: flex; justify-content: center; padding: 32px; }
  `],
})
export class HealthMonitorComponent implements OnInit {
  services: ServiceStatus[] = [];
  loading = false;

  constructor(private adminService: AdminService) {}

  ngOnInit() { this.refresh(); }

  refresh() {
    this.loading = true;
    this.adminService.getHealth().subscribe({
      next: (res: any) => {
        this.services = (res.services || []).map((s: any) => ({
          name: s.name,
          status: s.healthy ? 'healthy' : 'unhealthy',
          url: s.url || '',
          latency: s.latency_ms,
        }));
        this.loading = false;
      },
      error: () => {
        this.loading = false;
        // Fallback: show all services as unknown
        this.services = [
          'ipa-service', 'cdx-service', 'metadata-service', 'collection-service',
          'tree-service', 'crawl-service', 'search-service', 'analysis-service',
          'llm-gateway', 'rag-service',
        ].map(name => ({ name, status: 'unknown' as const, url: '' }));
      },
    });
  }
}
