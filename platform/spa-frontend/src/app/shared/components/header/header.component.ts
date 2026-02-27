import { Component, EventEmitter, Output } from '@angular/core';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatIconModule } from '@angular/material/icon';
import { MatButtonModule } from '@angular/material/button';

@Component({
  selector: 'app-header',
  standalone: true,
  imports: [MatToolbarModule, MatIconModule, MatButtonModule],
  template: `
    <mat-toolbar color="primary" class="app-toolbar">
      <button mat-icon-button (click)="toggleSidenav.emit()">
        <mat-icon>menu</mat-icon>
      </button>
      <span class="brand">ANAC Trasparenza</span>
      <span class="spacer"></span>
      <span class="version">v1.0.0</span>
    </mat-toolbar>
  `,
  styles: [`
    .app-toolbar {
      position: sticky;
      top: 0;
      z-index: 100;
    }
    .brand {
      margin-left: 8px;
      font-weight: 500;
      font-size: 18px;
    }
    .spacer { flex: 1; }
    .version {
      font-size: 12px;
      opacity: 0.7;
    }
  `],
})
export class HeaderComponent {
  @Output() toggleSidenav = new EventEmitter<void>();
}
