# BreadCrumb

Componente BreadCrumb personalizzato per Anac.

## Utilizzo

    <lib-anac-breadcrumb></lib-anac-breadcrumb>

    in route.module: 

    {
    path: 'home', component: HomePrivataComponent
    data: { breadcrumb: 'HomePage' },
    children: [
        {
            path: 'user',
            data: { breadcrumb: 'Profilo utente' },
            loadChildren: () => import('./_core/user-profile/user-profile.module').then(m => m.UserProfileModule)
        },
        {
            path: 'route', component: TestComponent, data: { breadcrumb: 'Route' },
        },
        ]
    },
 
## Implementazione
    @Input() id = this.utilityService.randomNumber(); --> Id generato randomicamente di base
