import { Routes } from '@angular/router';

export const ADMIN_ROUTES: Routes = [
  { path: '', redirectTo: 'health', pathMatch: 'full' },
  {
    path: 'health',
    loadComponent: () => import('./components/health-monitor/health-monitor.component').then(m => m.HealthMonitorComponent),
  },
  {
    path: 'tabella1',
    loadComponent: () => import('./components/tabella1-editor/tabella1-editor.component').then(m => m.Tabella1EditorComponent),
  },
  {
    path: 'config',
    loadComponent: () => import('./components/config-panel/config-panel.component').then(m => m.ConfigPanelComponent),
  },
  {
    path: 'templates',
    loadComponent: () => import('./components/templates/templates.component').then(m => m.TemplatesComponent),
  },
  {
    path: 'audit',
    loadComponent: () => import('./components/audit-log/audit-log.component').then(m => m.AuditLogComponent),
  },
];
