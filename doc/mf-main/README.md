# UI-KIT-APP

**UI-KIT-APP** e' un microfrontend angular che va ad esporre i componenti presenti all'interno della libreria UI-KIT.

## Indice

- Requisiti
- Installazione e Avvio
- Configurazione MF
- Import progetto nel portale-servizi
- Configuration
- TEST
- FAQ
- Maintainers


## Requisiti
    - Angular
    - Bootstrap-italia
    - Root-config
    - @anacnpm/anac-auth-app
    - Node V.12.22
    - npm package manager
    - Registry npm ANAC

## Installazione e Avvio


1. Installare tutte le dipendeze del progetto attravero il comando 'npm install';
    - NB. Assicurarsi di aver settato il registry corretto per scaricare le dipendenze delle librerie ANAC.[FAQ.1]
2. Avviare il comando 'npm run start';
3. Il progetto viene avviato sulla porta **[port]** definita nel package.json all'interno dello script corrispondente;

## Configurazione MF


Nel progetto assicurarsi di aver settato correttamente le costanti:
- **CONSTANTS.PATH_HOME**: costante in app-routing.module.ts --> corrisponde alla path di attivazione del MF
- **CONSTANTS.MF_UUID**: costante in main.single-spa.ts --> corrisponde al ID univoco del MF
- **assets/config/config.json** -> file configurazione (assicurarsi di impostare i valori dinamici del MF, in particolare gli endpoint verso i MS o ApiGateway).


### Import progetto nel portale-servizi


Affinchè il progetto venga visualizzato correttamente nella pagina web, deve essere importato e registrato correttamente nell'applicazione Portale Servizi (**root-config**).

##### locale:

assicurarsi che il MF sia registrato correttamente nei seguenti file:
1. src/config/importmaps/
    - importmap.json --> json di configurazione composta da 
        - { "imports": CONSTANTS.MF_UUID : <path-proxy-mf/main.js> };
    - importmap-MF --> json di configurazione attivazione 
         -   id: **CONSTANTS.MF_UUID**, activeWhen: **CONSTANTS.PATH_HOME**.
2. webpack.config.js : devServer.proxy: assicurarsi di aver impostato correttamente il reverse proxy del MF:
      >'/**path-proxy-mf**/': {
          &nbsp;&nbsp;&nbsp; target: 'http://localhost:**[port]**/',
          &nbsp;&nbsp;&nbsp; secure: true,
          &nbsp;&nbsp;&nbsp; changeOrigin: true,
          &nbsp;&nbsp;&nbsp; pathRewrite: { "^/**path-proxy-mf**/": "/" }
        },



## TEST


Sono stati creati dei test con i framework karma e jasmine.
Per eseguirli utilizzare il comando "npm run test" o npm "run test:ci".


## FAQ 


1. Assicurarsi di aver settato il registry corretto per scaricare le dipendenze delle librerie ANAC.[FAQ.1] La prima volta, si consiglia di cancellare il file package-lock.json per un'installazione pulita. 

Si consiglia di settare correttamenmte il file .npmrc:
         
         //gitlab.anticorruzione.it/api/v4/packages/npm/
         @anacnpm:registry=https://gitlab.anticorruzione.it/api/v4/packages/npm/:_authToken=6Gnop********p41QYm
         registry=http://registry.npmjs.org/
         strict-ssl=false



## Maintainers


- DXC
