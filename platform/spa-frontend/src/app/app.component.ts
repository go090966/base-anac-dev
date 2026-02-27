import { Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';
import { HeaderComponent } from './shared/components/header/header.component';
import { SidebarComponent } from './shared/components/sidebar/sidebar.component';
import { MatSidenavModule } from '@angular/material/sidenav';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [RouterOutlet, HeaderComponent, SidebarComponent, MatSidenavModule],
  template: `
    <mat-sidenav-container class="app-container">
      <mat-sidenav #sidenav mode="side" opened class="app-sidenav">
        <app-sidebar></app-sidebar>
      </mat-sidenav>
      <mat-sidenav-content class="app-content">
        <app-header (toggleSidenav)="sidenav.toggle()"></app-header>
        <main class="main-content">
          <router-outlet></router-outlet>
        </main>
      </mat-sidenav-content>
    </mat-sidenav-container>
  `,
  styles: [`
    .app-container {
      height: 100vh;
    }
    .app-sidenav {
      width: 260px;
      border-right: 1px solid #e0e0e0;
    }
    .app-content {
      display: flex;
      flex-direction: column;
      height: 100%;
    }
    .main-content {
      flex: 1;
      overflow-y: auto;
      background: #fafafa;
    }
  `],
})
export class AppComponent {
  title = 'ANAC Piattaforma Trasparenza';
}
