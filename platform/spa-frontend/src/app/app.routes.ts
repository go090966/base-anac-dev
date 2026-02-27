import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: '',
    redirectTo: 'dashboard',
    pathMatch: 'full',
  },
  {
    path: 'dashboard',
    loadComponent: () =>
      import('./features/dashboard/dashboard.component').then(m => m.DashboardComponent),
  },
  {
    path: 'collections',
    loadChildren: () =>
      import('./features/collections/collections.routes').then(m => m.COLLECTION_ROUTES),
  },
  {
    path: 'search',
    loadComponent: () =>
      import('./features/search/components/search.component').then(m => m.SearchComponent),
  },
  {
    path: 'ipa',
    loadComponent: () =>
      import('./features/ipa/components/ipa.component').then(m => m.IpaComponent),
  },
  {
    path: 'analysis/:collectionId',
    loadComponent: () =>
      import('./features/analysis/components/analysis.component').then(m => m.AnalysisComponent),
  },
  {
    path: 'chat/:collectionId',
    loadComponent: () =>
      import('./features/chat/components/chat.component').then(m => m.ChatComponent),
  },
  {
    path: 'admin',
    loadChildren: () =>
      import('./features/admin/admin.routes').then(m => m.ADMIN_ROUTES),
  },
  {
    path: '**',
    redirectTo: 'dashboard',
  },
];
