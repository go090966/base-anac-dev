## ANAC-LIB-AUTH

ANAC-LIB-AUTH è una libreria sviluppata per gestire l'autenticazione del portale **ANAC**

## DIPENDENZE

Libreria | Versione 
--- | --- 
**@angular/common** |  ^12.2.16
**@angular/core** |  ^12.2.16
**tslib** | ^2.3.0


## Installazione

Installare tutte le dipendenze della libreria.
```sh
vedi tabella dipendenze
```

Installare Anac-lib-ui-kit.
```sh
npm install @anac/anac-lib-ui-kit@x.x.x
```

in AppModule

```sh
  import { AnacLibAuthModule } from '@anac/anac-lib-auth';
  
  @NgModule({
      imports: [
        // lib
        AnacLibAuthModule,
      ]})
   export class AppModule { }
```


## Lista Services

**Auth Service** - Service di autenticazione
**Guard Service** - Service di guardia (limitazione accesso a pagine senza autenticazione)
**Interceptor** - Service http interceptor per errori 401 e 403

------------------------------------------------------------------------------------------------------------------

## Descrizione Services

# Auth Service

    Service che gestisce le operazioni di login e logout al portale, e controlla se l'utente è autenticato o meno.

------------------------------------------------------------------------------------------------------------------

# Guard Service

    Service che impedisce l'accesso a determinate pagine all'interno del portale senza aver effettuato l'autenticazione.
    Il service, quando si prova ad accedere a pagine che richiedono autenticazione, reindirizza automaticamente alla pagina di login, dopo aver visualizzato un messaggio che avvisa l'utente di non essere loggato.

------------------------------------------------------------------------------------------------------------------