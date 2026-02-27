# Spinner

Componente spinner personalizzato per anac, che comunica lo stato attivo di una richiesta HTTP.

## Utilizzo

    Importare il componente AnacLoaderComponent nella root del progetto 
    
    <anac-app-loader></anac-app-loader>

    Importare nei providers dell'AppModule 

    providers: [
    { provide: HTTP_INTERCEPTORS, useClass: LoaderInterceptorService, multi: true }
    ],

    