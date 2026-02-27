import { Routes } from '@angular/router';

export const COLLECTION_ROUTES: Routes = [
  {
    path: '',
    loadComponent: () =>
      import('./components/collection-list/collection-list.component').then(m => m.CollectionListComponent),
  },
  {
    path: 'new',
    loadComponent: () =>
      import('./components/collection-create/collection-create.component').then(m => m.CollectionCreateComponent),
  },
  {
    path: ':id',
    loadComponent: () =>
      import('./components/collection-detail/collection-detail.component').then(m => m.CollectionDetailComponent),
  },
];
