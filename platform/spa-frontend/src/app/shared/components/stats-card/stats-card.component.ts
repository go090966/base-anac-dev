import { Component, Input } from '@angular/core';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';

@Component({
  selector: 'app-stats-card',
  standalone: true,
  imports: [MatCardModule, MatIconModule],
  template: `
    <mat-card class="stats-card">
      <div class="stats-icon" [style.background]="iconBg">
        <mat-icon>{{ icon }}</mat-icon>
      </div>
      <div class="stats-content">
        <div class="stats-value">{{ value }}</div>
        <div class="stats-label">{{ label }}</div>
      </div>
    </mat-card>
  `,
  styles: [`
    .stats-card {
      display: flex;
      align-items: center;
      padding: 16px;
      min-width: 180px;
      gap: 16px;
    }
    .stats-icon {
      width: 48px;
      height: 48px;
      border-radius: 12px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: white;
    }
    .stats-value {
      font-size: 24px;
      font-weight: 600;
      line-height: 1.2;
    }
    .stats-label {
      font-size: 13px;
      color: #888;
    }
  `],
})
export class StatsCardComponent {
  @Input() icon = 'info';
  @Input() value: string | number = '0';
  @Input() label = '';
  @Input() iconBg = '#3f51b5';
}
