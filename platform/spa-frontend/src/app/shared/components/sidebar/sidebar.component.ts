import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive } from '@angular/router';
import { MatListModule } from '@angular/material/list';
import { MatIconModule } from '@angular/material/icon';

@Component({
  selector: 'app-sidebar',
  standalone: true,
  imports: [RouterLink, RouterLinkActive, MatListModule, MatIconModule],
  template: `
    <div class="sidebar-header">
      <img src="assets/anac-logo.svg" alt="ANAC" class="logo" onerror="this.style.display='none'">
      <h3>Piattaforma Trasparenza</h3>
    </div>
    <mat-nav-list>
      <a mat-list-item routerLink="/dashboard" routerLinkActive="active">
        <mat-icon matListItemIcon>dashboard</mat-icon>
        <span matListItemTitle>Dashboard</span>
      </a>
      <a mat-list-item routerLink="/collections" routerLinkActive="active">
        <mat-icon matListItemIcon>folder_open</mat-icon>
        <span matListItemTitle>Collezioni</span>
      </a>
      <a mat-list-item routerLink="/search" routerLinkActive="active">
        <mat-icon matListItemIcon>search</mat-icon>
        <span matListItemTitle>Ricerca Globale</span>
      </a>
      <a mat-list-item routerLink="/ipa" routerLinkActive="active">
        <mat-icon matListItemIcon>business</mat-icon>
        <span matListItemTitle>Ricerca PA</span>
      </a>

      <div class="nav-section">Amministrazione</div>
      <a mat-list-item routerLink="/admin" routerLinkActive="active">
        <mat-icon matListItemIcon>settings</mat-icon>
        <span matListItemTitle>Configurazione</span>
      </a>
      <a mat-list-item routerLink="/admin/tabella1" routerLinkActive="active">
        <mat-icon matListItemIcon>table_chart</mat-icon>
        <span matListItemTitle>Tabella 1</span>
      </a>
      <a mat-list-item routerLink="/admin/health" routerLinkActive="active">
        <mat-icon matListItemIcon>monitor_heart</mat-icon>
        <span matListItemTitle>Health Monitor</span>
      </a>
      <a mat-list-item routerLink="/admin/audit" routerLinkActive="active">
        <mat-icon matListItemIcon>history</mat-icon>
        <span matListItemTitle>Audit Log</span>
      </a>
    </mat-nav-list>
  `,
  styles: [`
    .sidebar-header {
      padding: 16px;
      text-align: center;
      border-bottom: 1px solid #e0e0e0;

      .logo {
        width: 48px;
        height: 48px;
        margin-bottom: 8px;
      }

      h3 {
        margin: 0;
        font-size: 14px;
        color: #555;
      }
    }

    .nav-section {
      padding: 16px 16px 4px;
      font-size: 11px;
      font-weight: 500;
      text-transform: uppercase;
      color: #999;
      letter-spacing: 0.5px;
    }

    .active {
      background-color: rgba(63, 81, 181, 0.08) !important;
      color: #3f51b5;
    }
  `],
})
export class SidebarComponent {}
