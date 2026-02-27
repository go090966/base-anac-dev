# language

This library was generated with [Angular CLI](https://github.com/angular/angular-cli) version 12.2.16.

## ANAC-LIB-language

ANAC-LIB-language è una libreria che permette la gestione centralizzata della lingua
Ogni app dovrà avere i suoi file JSON multilingua sotto la path assets/i18n/  en-EN | it-IT | ...

## DIPENDENZE


Libreria | Versione 
--- | --- 
**@angular/common** |  ^12.2.16 
**@angular/core** |  ^12.2.16
**tslib** | ^2.3.0
**@ngx-translate/core** | ^14.0.0
**@ngx-translate/http-loader** | ^7.0.0

## Installazione

Installare Anac-lib-language localmente.
1. Installare tutte le dipendenze della libreria 'npm install'.
2. Eseguire il comando 'npm run build:watch' nel terminale del progetto della libreria
3. Copiare il percorso dei dist stampato in console dopo che la libreria ha compilato 
4. Eseguire il seguente compando nel terminale del progetto in cui si desidera installare la libreria
```sh
npm install "{percorso-iniziale-del-progetto}\StarterKit-ANAC\anac-lib-language\dist\anac\anac-lib-language"
```
-----------------------------------------------------------------------------------------------------------

Importare la libreria 

Modulo i18n contenuto nello starter-kit:

```sh

      export function HttpLoaderFactory(http: HttpClient) {
        return new TranslateHttpLoader(http, assetUrl('../assets/i18n/'), '.json');
      }

      @NgModule({
        declarations: [],
        imports: [
          CommonModule,
          HttpClientModule,
          AnacLibInternationalizationModule.forRoot({ locale_id: 'it-IT' }),
          TranslateModule.forRoot({
            loader: {
              provide: TranslateLoader,
              useFactory: HttpLoaderFactory,
              deps: [HttpClient]
            }
          })
        ],
        exports: [
          AnacLibInternationalizationModule,
          TranslateModule
        ]
      })
      export class I18nModule { }

```


in AppModule importare il modulo i18n


```sh

  @NgModule({
      imports: [
        // lib
      I18nModule
      ]
   export class AppModule { }
```

## SCRIPT

build -> compila la libreria generando l'output in una cartella chiamata /dist

build:watch -> esegue la build della libreria, in caso di cambiamenti all'interno della libreria viene eseguita la build automaticamente

build:prod -> compila la libreria in modalita' produzione con i parametri specifici


## use

in HTML: 

```sh
   <div [innerHTML]="'hello' | translate"></div>
```

in TS:
```sh
   return this.localizationService.traslate('hello');
```