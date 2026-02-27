# UI-KIT

This library was generated with [Angular CLI](https://github.com/angular/angular-cli)

## ANAC-LIB-UI-KIT

ANAC-LIB-UI-KIT è una libreria sviluppata sulla base di bootstrap-italia e personalizzata secondo le linee guida **AGID**
La libreria è stata personalizzata per rispettare la WEB-IDENTITY di **ANAC**

## DIPENDENZE


Libreria | Versione 
--- | --- 
**@angular/common** |  ^12.2.16 
**@angular/core** |  ^12.2.16
**bootstrap**| ^4.4.0
**bootstrap-italia** |  2.0.0
**tslib** | ^2.3.0
**@ng-bootstrap/ng-bootstrap**| ^5.1.4
**@ng-select/ng-select** | ^6.1.0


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
  import { AnacLibUiKitModule } from '@anac/anac-lib-ui-kit';
  
  @NgModule({
      imports: [
        // lib
        AnacLibUiKitModule,
      ]})
   export class AppModule { }
```

in style.scss

```sh
  @import 'anac-styles.scss';
```


## Lista Componenenti

- **Button** - Componente personalizzato Button
- **Card** - Componente generico Card
- **Carousel** - Componente generico Carousel
- **Cookie** - Componente personalizzato Cookie
- **Modal** - Componente generico Modal
- **Pagination** - Componente generico e personalizzato Pagination
- **Spinner** - Componente personalizzato Spinner
- **Table** - Componente generico Table
- **Toaster** - Componente generico Toaster
- **Sidebar** - Componente personalizzato Sidebar, gestione basata sulle rotte
- **Alert** - Wrapper generico Alert
- **Collapse** -  Wrapper personalizzato Collapse
- **Collout** - Wrapper personalizzato Collout
- **Help** - Btn help
- **Filtri Dinamici** - Filtri dinamici
- **Avviso informativo** - Avviso informativo
- **Torna Indietro** - Componente Torna Indietro
- **Accordion** - Componente Accordion

## I18N gestine multilingua.

inserire le seguenti traduzioni nei file di lingua:

           "ui-kit": {
            "cancel": "Cancella",
            "elementi": "Elementi",
            "readMore": "A cosa serve",
            "quickGuide": "Guida rapida",
            "accedi": "Accedi",
            "accediServizio": " Accedi al servizio",
            "ok": "Ok",
            "cancella": "Cancella",
            "chiudi": "Chiudi",
            "attenzione": "Attenzione",
            "azioni": "Azioni",
            "next": "Avanti",
            "previous": "Indietro",
            "Annulla": "Annulla",
            "si": "Sì",
            "no": "No",
            "mostrati": "Mostrati",
            "of": "su",
            "risultati": "risultati",
            "helpOnlineAiuto": "Hai bisogno di aiuto?",
            "guidaOnline": "Guida rapida"
        },

# DESCRIZIONE COMPONENTI
--------------------------------------------------------------------------------------------------------
# Button

Componente bottone che utilizza la libreria bootstrap italia personalizzato per anac.

## Utilizzo

    BOTTONI STANDARD

    <div class="ml-2 mr-2">
        <lib-anac-button [size]="buttonSize.md" [color]="themeColor.primary" [outline]="false" [disabled]="true" (click)="consoleLog('btn-1')">
             PRIMARY
        </lib-anac-button>
    </div>


    BOTTONI SPID, CNS, CIE

    <div class="ml-2 mr-2">
        <lib-anac-spid-button [route]="'/home'" (spidClick)="getValue($event)"></lib-anac-spid-button>
    </div>
    <div class="ml-2 mr-2">
        <lib-anac-cns-button [route]="'/home'" (cnsClick)="getValue($event)"></lib-anac-cns-button>
    </div>
    <div class="ml-2 mr-2">
        <lib-anac-cie-button [route]="'/home'" (cieClick)="getValue($event)"></lib-anac-cie-button>
    </div>


## Implementazione

    IMPLEMENTAZIONE BOTTONI STANDARD

    @Input() color?: ThemeColor --> definisce il background del bottone
    @Input() size?: ButtonSize  --> definisce la grandezza del bottone
    @Input() disabled?: boolean --> true: bottone disabilitato, false: bottone attivato
    @Input() outline?: boolean  --> true: definisce un bottone con stile outline in base al color, false: bottone normale
    @Input() trasparentArrow? : 'left'|'right'; --> crea un bottone trasparente con freccia a destra o sinistra


    ButtonSize{ 
        lg = 'lg',
        md = 'md',
        sm = 'sm',
        xs = 'xs',
        }


    ThemeColor{
        primary = 'primary',
        secondary = 'secondary',
        danger = 'danger',
        warning = 'warning',
        info = 'info',
        success = 'success',
        light = 'light',
        dark = 'dark',
        }
    
    IMPLEMENTAZIONE BOTTONI SPID, CNS, CIE

    @Input() id = this.utilityService.randomNumber(); --> id componente
    @Input() route?: string;                             --> routing del bottone
    @Output() click = new EventEmitter<any>();        --> output bottone
    

--------------------------------------------------------------------------------------------------------
# Card

Componente Card modulare che mostra degli elementi fissi (Titolo e testo) ed altri elementi in base a option.

## Utilizzo

    <div class="mt-3">

        <lib-anac-card [title]="'Lorem Ipsum'" [option]="option">

            <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. <em>Lorem Ipsum</em> has been the industry's
            standard dummy text ever since the 1500s.

        </lib-anac-card>

    </div>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente

    @Input() title ?: string; --> campo opzionale, Titolo della Card

    @Input() option ?: AnacCardOptions; --> campo opzionale, vari elementi che verranno visualizzati nella card

     AnacCardOptions:{
        functionCard?:                          --> Funzione che puo' essere attivata attraverso il tasto "Leggi di più" (se non presente infoRoute)
        infoRoute?: string;                     --> Path su cui verrà effettuato il routing al click di "Leggi di più"
        background?: 'primary' | 'secondary';   --> Background card
        date?: string;                          --> Campo Data
        category?: string;                      --> Categoria card
        signature?: string;                     --> Firma nel footer
        tag?: string;                           --> Tag card
        iconLink?: string;                      --> Url di riferimento per l'immagine
        iconName?: string;                      --> Testo di riferimento all'iconLink
        readMoreLabel?: string;                 --> Label del btn della card
        footerTag?: [FooterTag];                --> array di Footertag della card
    }
    export class FooterTag{
        tagType?: string; // Anticorruzione(AC) Contratti pubblici(CP) Trasparenza(TS), Sviluppo (KIT)
        tagName?: string; // Label
        image?: string; // path SVG
    }

# Card Menu

Componente Card-Menu modulare che mostra degli elementi fissi (Titolo e testo) ed altri elementi in base a option.

## Utilizzo

    <div class="row w-100">

        <div class="col-12 col-lg-6 col-xxl-4">
            <lib-anac-card-menu [option]="option">
                <div>Servizio ad accesso libero per i Cittadini e le Imprese</div>
            </lib-anac-card-menu>
        </div>

    </div>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente

    @Input() option?: AnacCardMenuOptions; --> campo opzionale, vari elementi che verranno visualizzati nella card

    import { FooterTag } from './anac-card-options';
    
    AnacCardMenuOptions:{
        title?: string;                         --> Titolo card
        readMore?: string;                      --> Path su cui verrà effettuato il routing al click di "A cosa serve"
        guidaRapida?: string;                   --> Path su cui verrà effettuato il routing al click di "Guida rapida"
        serviceLink?: string;                   --> Path del servizio interno su cui verrà effettuato il routing al click di "Accedi al servizio"
        servizioEsternoUrl?: string;            --> Path del servzio esterno su cui verrà effettuato il routing al click di "Accedi al servizio"
        footerTag?: [FooterTag];                --> Array di Footertag della card
        onlyAuth?: boolean;                     --> Variabile che indica il servizio di accesso riservato
        roles = [];                             --> Array di ruoli
        language?: string;     --> Variabile che indica la lingua
        disabled?: boolean;                     --> Variabile che permette l'accesso al servizio
    }


# Carousel

Il carousel è una presentazione per scorrere una serie di contenuti, costruito con trasformazioni CSS 3D e JavaScript. Funziona con una serie di blocchi di codice HTML personalizzati attravreso una serie di option. Include anche il supporto per i controlli e gli indicatori precedente/successivo ed i dots di indicazione posizione.


## Utilizzo

    <div class="mt-3">
        <lib-anac-carousel [title]="'News'" [elements]="elements" [arrow]="false" [readAll]="'/home'"></lib-anac-carousel>
    </div>


## Implementazione


    @Input() id ?: number                           --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() title ?: string;                       --> campo opzionale, Titolo della Card
    @Input() elements!: Array<CarouselElement>;     --> elementi del carousel 
    @Input() arrow?: boolean;                       --> true se mostrare gli indicatori precedente/successivo, false altrimenti
    @Input() readAll?: string;                      --> routerLink alla sezione di riferimento, se non impostato verrà nascosta la sezione

    CarouselElement {
        option?: AnacCardOptions;    --> option della card (rifarsi alla documentazione Card)
        title?: string;              --> titolo della Card
        body?: [innerHTML];          --> innerHTML, contenuto del body
    }


--------------------------------------------------------------------------------------------------------

# Cookie

Componente Cookie che appare come banner in basso al viewport

Una volta cliccato su "Accetto", nel Local Storage verrà creata una row come la seguente:
    
    |Key                 | Value|
    |--------------------|:----:|
    |cookieAccettazione  | true |


## Utilizzo

    <anac-app-cookie> Descrizione </anac-app-cookie>

## Implementazione

    #Service - AnacCookieService

    private cookie : boolean

    @Input confirm -> label btn conferma, di default 'Conferma'
    @function setCookie(boolean)  
    @function getCookie(): boolean 
 

    
--------------------------------------------------------------------------------------------------------

# Modal

Componente che utilizza bootstrap italia personalizzato per anac utilizzato per aprire finestre modali per mostrare contenuti in evidenza, notifiche agli utenti, o contenuti personalizzati.

## Utilizzo

    Il modal e' un entry component.
    Per essere inizializzato:

    opzioniEsistenzaPratiche = new ModalOption();
    opzioniEsistenzaPratiche.closable = false;
    opzioniEsistenzaPratiche.header = header;
    opzioniEsistenzaPratiche.body = body;
    opzioniEsistenzaPratiche.buttons = ...;

    modalNotClosable: NgbModalOptions = { backdrop: 'static', keyboard: false, centered: true };
    subject = new Subject<boolean>();
    modal = this.modalService.open(GenericModalAnacComponent, modalNotClosable);
    modal.componentInstance.options = opzioniEsistenzaPratiche;
    modal.componentInstance.subject = subject;

## Implementazione

    A questo componente e' affiancato un servizio che offre due funzioni: 
    
    @function() openModalGenerico(header, body, btnArray?) 
    @function() openModalErrore(body, btnArray?, noHome?)

    openModalGenerico -->
    
    @Input() header!: string --> titolo del modale
    @Input() body!: string   --> descrizione del modale
    @Input() btnArray?: any  --> set di bottoni che vogliamo nel modale, se non passato inserisce due bottoni 
    standard (annulla e continua)
    @Input() lang?: string -> lingua

    openModalErrore --> 
    
    @Input() body!: string   --> descrizione del modale
    @Input() btnArray?: any  --> set di bottoni che vogliamo nel modale, se non passato crea un bottone di reindirizzamento alla home (se noHome != null) 
    @Input() noHome?: any    --> se != null il bottone creato automaticamente reinderizza alla home  
    @Input() lang?: string -> lingua


    ModalOption{
        header: string;    --> titolo del modale
        closable: boolean; --> se chiudibile o meno
        body: string;      --> corpo del modale
        footer: string;    --> corpo del footer
        style?: {          
          width?: string;  
        };
        buttons: {         
          label: string;   --> nome del bottone
          route?: string;  --> routing del bottone
          style?: THEME_COLORS_ENUM;  --> colore del bottone
          functionBtn?: any;  --> funzione associata al bottone
          value?: boolean; --> subject.next
        }
    }

## Esempio

    constructor(
        private genericModalService: ModalAnacService
    ) { }

    openModalCustom() {

    const funzioneConferma = async (): Promise<void> => {
        this.logMessage('funzione custom');
    };
    const customBtn = [];
    const btn = {
        label: UI_LABELS_ANAC.CHIUDI,
        route: null,
        style: THEME_COLORS_ENUM.PRIMARY_OUTLINE,
        functionBtn: null
    };
    const btn2 = {
        label: UI_LABELS_ANAC.CONFERMA,
        route: null,
        style: THEME_COLORS_ENUM.PRIMARY,
        functionBtn: funzioneConferma
    };
    customBtn.push(btn);
    customBtn.push(btn2);
    this.genericModalService.openModalGenerico('Generic Modal', 'Sei sicuro di voler chiudere la pagina?', customBtn);
    }


    logMessage(message: string) {
        console.log(message);
    }

--------------------------------------------------------------------------------------------------------

# Pagination

Componente di paginazione che mostra una serie di contenuti correlati tra loro in più pagine, permettendo all'utente di scegliere quanti contenuti mostrare per pagina e indica quanti contenuti sono mostrati.

## Utilizzo

    <div class="d-flex justify-content-center p-2">
        <lib-anac-pagination [option]="optionPagination" (pageChange)="handlePagination($event)">
        </lib-anac-pagination>
    </div>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente

    @Input() option = new AnacOptionPagination(); --> opzioni della paginazione

    @Output() pageChange = new EventEmitter<AnacOptionPagination>(); --> Ritorna i dati aggiornati della paginazione

    AnacOptionPagination{
        collectionSize : number;        --> Numero totale di elementi
        page : number;                  --> Numero della pagina corrente
        pageSize : number;              --> Numero di elementi da visualizzare in una pagina
        numOfPageSize : Array<number>;  --> Array dei pageSize selezionabili (default: 5/10/20) 
        language: string --> lingua
    }     

 --------------------------------------------------------------------------------------------------------   

# Spinner

Componente spinner personalizzato per anac, che comunica lo stato attivo di una richiesta HTTP.

## Utilizzo

    Importare il componente AnacLoaderComponent nella root del progetto 
    
    <anac-app-loader></anac-app-loader>

    Importare nei providers dell'AppModule 

    providers: [
    { provide: HTTP_INTERCEPTORS, useClass: LoaderInterceptorService, multi: true }
    ],

--------------------------------------------------------------------------------------------------------


# Table

Tabella che visualizza degli elementi e permette di effettuare operazioni su di essi

## Utilizzo

    <div>
        <lib-anac-table [optionPagination]="optionPagination" (pageChange)="handlePagination($event)"
        (orderChange)="handleChangeOrder($event)"
        [option]="optionTable"></lib-anac-table>
    </div>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente

    @Input() optionPagination = new AnacOptionPagination(); --> Vedi pagination component

    @Input() option = new AnacOptionTable(); --> opzioni del componente Table

    @Output() pageChange = new EventEmitter<AnacOptionPagination>(); --> Ritorna i dati aggiornati della paginazione

    AnacOptionTable{
        labelColumns!: 
            Array<{id: string; label: string; order?: boolean; def?: boolean }>     
            | Array<AnacHeaderTh> 
            | Array<string>;
                                                            -->(campo obbligatorio) Array che contiene le etichette delle colonne della table o oggetto AnacHeaderTh per ordinamento 
        row ?: Array<AnacRowTable>;                         -->(campo opzionale) Array che contiene le righe della table, se non indicato, la costruzione delle row è demandata all'<ng-content></ng-content>
        pagination ?: boolean;                              -->(campo opzionale) True se vengono passate le optionPagination, false se si vuole demandare la paginazione all'<ng-content></ng-content>
        tableSize?: 'xs'| 'sm' | 'md' | 'lg' | 'xl';        -->(campo opzionale) Dimensione Table
        scrollable ?: boolean;                              -->(campo opzionale) True dimensione fissa scrollabile, false altrimenti
        actions ?: boolean;                                 -->(campo opzionale) True se viene passato row<AnacRowTable>, false se si vogliono demandare le azioni all'<ng-content></ng-content>
        borders?: boolean;                                              -->(campo opzionale) True: table visualizzata con bordi , false: table visualizzata senza bordi
        colors?:'headerDark'|'tableDark'|'headerLight'|'alternate';     -->(campo opzionale) Colori Table
        language?: string;
    }

    AnacRowTable {
        values: Array<AnacColumn>;          --> Valori delle colonne della singola row
        actions: Array<AnacTableAction>;    --> Lista di azioni della singola row
    }

    AnacColumn {
        value: string;                                                          --> valore da mostrare
        type?: 'string' | 'number' | 'currency' | 'date' | null                 --> tipo associato al valore
        tooltip?: string | null | undefined;                                    --> W.I.P
    }

    AnacTableAction {
        label: string;      --> Label da mostrare
        action: any;        --> Azione da eseguire : è una function passata al componente che verrà eseguita
    }
    export class AnacHeaderTh {
        id!: string;                --> id campo
        label!: string;             --> label da mostrare
        order?: boolean;            --> se è previsto ordinamento
        def?: boolean;              --> de di default è il campo ordinato
    }
    
--------------------------------------------------------------------------------------------------------

  
 
# Toaster

Componente toast che utilizza bootstrap italia personalizzato per anac. Invia una notifica push e si differenzia in tre tipologie: toast ok, toast danger e toast warning

## Utilizzo

    Importare il componente AnacLibToastsComponent nella root del progetto 
    
    <anac-lib-toasts></anac-lib-toasts>

## Implementazione

    @Service()
    AnacLibToastService

    Funzioni a supporto:

    @funcion() okToast(message: string)         --> ha in input un messaggio e mostra un toast di success 
    @funcion() alertToast(message: string)      --> ha in input un messaggio e mostra un toast di alert 
    @funcion() warningToast(message: string)    --> ha in input un messaggio e mostra un toast di warning 


--------------------------------------------------------------------------------------------------------
# Stepper

Gli “Stepper” mostrano l’avanzamento del progresso di una procedura a più passi attraverso la numerazione dei passi stessi. Il componente è basato sulla libreria bootstrap-italia ed è stato personalizzato per essere conforme agli standard ANAC


## Utilizzo

    <div class="mt-5">
        <lib-anac-stepper [option]="option" (handleStepper)="handleStep($event)" [step]="step">
            <div [ngSwitch]="step" class="pt-1">
                <div *ngSwitchCase="1">
                    <lib-anac-card> Step 1 Works </lib-anac-card>
                </div>
                <div *ngSwitchCase="2">
                    <lib-anac-card>
                        <div>Step 2 Works</div>
                        <div class="m-5">
                            <div class="form-check">
                                <input id="checkbox1" type="checkbox" [checked]="check2" (change)="changed($event)">
                                <label for="checkbox1">Cliccami per andare avanti</label>
                            </div>
                        </div>
                    </lib-anac-card>
                </div>
                <div *ngSwitchCase="3">
                    <lib-anac-card>  Step 3 Works </lib-anac-card>
                </div>
                <div *ngSwitchDefault>
                    <lib-anac-card>  404  </lib-anac-card>
                </div>
            </div>
        </lib-anac-stepper>
    </div>


  ngOnInit(): void {
    this.initStepper();
  }

  handleStep(event: number) {
    this.step = event;
    this.validityStep();
  }

  changed(evt: any) {
    this.check2 = evt.target.checked;
    this.validityStep();
  }

  validityStep() {
    switch (this.step) {
      case 1:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
      case 2:
        this.option.blockNext = !this.check2; // disabilito avanti se non è è attiva checkbox
        this.option.blockPrevious = false;
        break;
      case 3:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
      default:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
    }
  }

  initStepper() {
    const stepper = ['Step 1 ', 'Step 2', 'Step 3'];  // stepper label
    this.option.clickable = true; // stepper cliccabili
    this.option.stepperLabel = stepper; // label
  }


## Implementazione


    @Input() id ?: number                                      --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() option!: AnacOptionStepper;                       --> option del componente
    @Input() step?: number;                                    --> campo che indica lo step di partenza
    @Output() handleStepper = new EventEmitter<number>();      --> output dello stepper corrente
    @Input() next = 'Avanti';                                  --> label btn avanti, di default 'Avanti'
    @Input() prev = 'Indietro';                                --> label btn indietro, di default 'Indietro'

    AnacOptionStepper {
        stepperLabel: Array<string>;    --> lista degli steper da mostrare
        clickable: boolean;             --> permette la navigazione di step usando l'header dello stepper
        blockNext: boolean;             --> boolean, indica se si può andare avanti nello stepper
        blockPrevious: boolean;         --> boolean, indica se si può andare indietro nello stepper
        hideButton: boolean;            --> boolean, indica se nascondere i bottoni avanti/indietro
    }



--------------------------------------------------------------------------------------------------------
# Avatar

Componente avatar basato su boostrap-italia personalizzato per Anac.

## Utilizzo

    <div class="mt-5">
        <lib-anac-avatar [options]="aOptions" [label]="'William Franciosi'"></lib-anac-avatar>
    </div>

## Implementazione
    @Input() options : AvatarOptions;                    --> Opzioni dell'avatar

    @Input() label : string;                             --> Nome 

    @Input() id = this.utilityService.randomNumber(); --> Id generato randomicamente di base

    AvatarOptions{
        nameAndSurnamePic?: boolean;                          --> immagine con iniziali
        profileImage?: string;                                --> src dell'immagine dell'avatar
        size?: 'xs'|'sm'|'lg'|'xl'|'xxl';                     --> size dell'avatar
        color?: 'primary'|'secondary'|'green'|'orange'|'red'; --> colore di sfondo dell'avatar
        extraText?: string;                                   --> informazioni aggiuntive
        id?:string;                                           --> id del componente
    }


--------------------------------------------------------------------------------------------------------
# Tab

Componente Tab personalizzato per anac. Il componente fa utilizzo di un componente figlio dove andremo a definire il contenuto delle varie tabs.

## Utilizzo

    <div>
        <lib-anac-tab [options]="tOptions">
            <lib-anac-tab-fields [id]="'tab1-prova'">Lorem Ipsum 1</lib-anac-tab-fields>
            <lib-anac-tab-fields [id]="'tab2-prova'" [active]="true">Lorem Ipsum 2</lib-anac-tab-fields>
            <lib-anac-tab-fields [id]="'tab3-prova'">Lorem Ipsum 3</lib-anac-tab-fields>
        </lib-anac-tab>
    </div>


    <lib-anac-tab-fields [id]="'tab3-prova'">Lorem Ipsum 3</lib-anac-tab-fields>

## Implementazione

    Implementazione componente tab
    
    @Input() options? : TabOptions; --> Opzioni della tabella


    TabOptions{
        vertical = false;                -->tabella verticale (se non definito o false tabella orizzontale)
        invertedVertical?: boolean;      -->tabella verticale ma con tabs a destra
        tabs? : Array<SingleTabOptions>; -->array delle varie tabs
    }

    SingleTabOptions{
        label?: string;                  -->nome della tab
        id? : string;                    -->id della tab
        active? : boolean;               --> se attiva
        disabled?: boolean;             --> se disabilitata
        icon? : string;                  -->se si vuole un'icona qui si definisce il path
        action?: function                --> se si vuole associare una funzione al click della tab
    } 

    Implementazione comonete figlio

    @Input() id : string;                -->id della tab associata

    @Input() active? : boolean;          -->se lo si vuole visualizzato al caricamento della pagina


--------------------------------------------------------------------------------------------------------
# Dropdown

Componente dropdown che attiva o disattiva overlay contestuali per visualizzare liste di link (altro) tramite menù a tendina.

## Utilizzo

    <div class="ml-2 mr-2 mt-5">
        <lib-anac-dropdown [option]="dpOptions2" [label]="'dropdown bottone'"></lib-anac-dropdown>
    </div>

    <div class="ml-2 mr-2 mt-5">
        <lib-anac-dropdown  [label]="'dropdown senza opt'">
            <ul class="link-list">
                <li class="no-hover"><a class="list-item" aria-disabled="true">btn-1</a></li>
                <li class="no-hover"><a class="list-item">btn-2</a></li>
            </ul>
        </lib-anac-dropdown>
    </div>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() option : DropdownOptions --> opzioni del componente Dropdown
    @Input() label : string --> Testo visualizzato sulla Dropdown

    DropdownOptions{
        button?: boolean; --> true: la dropdown è un bottone (grafico), false: la dropdown è un bottone (testo)
        dotsMenu?: boolean; --> true: la dropdown è un bottone "pointed", false: rispetta la condizione di "button"
        color?: 'primary' | 'secondary' | 'danger'; --> colore del bottone
        droptype?: 'up' | 'right' | 'left'; --> Indica la direzione in cui si aprirà il componente dropdown (se omesso, si apre verso il basso)
        azioni?: Array<ActionOptions>; --> Azioni del menu a tendina
        fw?: boolean;
    }
    ActionOptions{
        label: string; --> Nome azione
        disabled? boolean; --> true: azione disattivata
        active?: boolean; --> true: cliccabile, false: non cliccabile
        header?: boolean; --> true: l'azione sarà un header all'interno del menu a tendina
        divider?: boolean; --> true: l'azione sarà un divisore all'interno del menu a tendina
        large?: boolean; --> true: azione (dimensione) grande all'interno del menu a tendina
        icon?: string; --> Icona affianco all'azione (passata tramite assetUrl(string))
        infoRoute?: string; --> Effettua il routing
    }


--------------------------------------------------------------------------------------------------------
# Callout

Il wrapper callout che utilizza bootstrap italia personalizzato per anac che serve ad evidenziare alcune parti del testo.

## Utilizzo

    <div>
        <lib-anac-collout-wrapper [id]="'collout3'" [title]="'Success'" [option]="'success'">
            <div>
                <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
                industry's standard dummy text ever since the 1500s.
            </div>
        </lib-anac-collout-wrapper>
    </div>

## Implementazione

    In particolare possiamo personalizzare il nostro wrapper andando a inserire o meno un titolo. (L'id e' generato randomicamente).
    
      @Input() id = this.utilityService.randomNumber();  --> id del wrapper collout
      @Input() title?;                                      --> titolo del wrapper collout
      @Input() option?;                                     --> opzioni del wrapper collout


--------------------------------------------------------------------------------------------------------
# Popover

Componente popover info basato su boostrap personalizzato per Anac

## Utilizzo
    <div class="row d-flex justify-content-center mt-5">
        <button type="button" class="btn btn-outline-primary me-2" placement="top"
            ngbPopover="Vivamus sagittis lacus vel augue laoreet rutrum faucibus." popoverTitle="Popover on top">
            Popover on top
        </button>
    </div>

## Implementazione

    tags:
    
    placement    --> posizione del popover
  
    ngbPopover   --> body del popover

    popoverTitle --> titolo del popover
    

--------------------------------------------------------------------------------------------------------
# Popover Info

Componente popover info basato su boostrap personalizzato per Anac

## Utilizzo

    <div class="row d-flex justify-content-center mt-5">
        <lib-anac-popover-info [options]="pOptions"></lib-anac-popover-info>
    </div>

## Implementazione

    @Input() options? : PopoverInfoOptions;               --> opzioni del popover

    @Input() id = this.utilityService.randomNumber();  --> id del componente generato randomicamente

    PopoverInfoOptions{
        label? : string;                                  --> nome del popover
        labelPopover? : string;                           --> titolo che apparira' dentro al popover
        body? : string;                                   --> descrizione
        position? : 'top' | 'right' | 'bottom' | 'left';  --> dove appare il popover
    }   


--------------------------------------------------------------------------------------------------------
# Tooltip

Tooltip che mostra un breve messaggio a comparsa
La libreria utilizzerà il componente tooltip di NgBootstrap customizzato secondo la web identity di Anac

## Utilizzo

Importare il modulo NgbModule nell'app. 
Importare folio di stile anac-styles.scss nello styles dell'applicazione.

## Esempio

    <button type="button" class="btn btn-outline-secondary mr-2" ngbTooltip="Esempio di Tooltip" placement="top">
         Tooltip Button
    </button>

    Dove ngbTooltip sarà il testo racchiuso del tooltip, e placement sarà la direzione in cui si aprirà la tooltip


--------------------------------------------------------------------------------------------------------
# Slider

Componente Slider che permette di selezionare un valore scorrendo su una barra

## Utilizzo

    <div class="d-flex align-items-center ml-2 mr-2">
        <lib-anac-slider [label]="'Esempio slider da 1 a 5'" (selectedRating)="handleSlide($event)"></lib-anac-slider>
    </div>

## Implementazione

    @Input() id = this.utilityService.randomNumber();    --> id del componente generato randomicamente    
    @Input() label?: string;                                --> Testo sopra lo slider
    @Input() ratingNumber = 5;                              --> Numero di possibili valori
    @Output() selectedRating = new EventEmitter<any>();     --> Restituisce il valore selezionato


--------------------------------------------------------------------------------------------------------
# Raiting

Componente di raiting personalizzato per Anac

## Utilizzo

    <div class="row d-flex justify-content-center mt-5">
        <lib-anac-raiting (selectedRating)="changeRaiting($event)"></lib-anac-raiting>
    </div>

## Implemetazione

    @Input() id = this.utilityService.randomNumber();  --> id del componente

    @Output() selectedRating = new EventEmitter<any>();   --> output del componente (stella selezionata dall'utente)
    @Output() selectedRating = new EventEmitter<any>();   --> output del componente (stella selezionata dall'utente)


--------------------------------------------------------------------------------------------------------
# Toggle

Componente toggle basato su bootstrap italia personalizzato per Anca

## Utilizzo

    <div class="row d-flex justify-content-center mt-5">
        <lib-anac-toggle (emittedValue)="getValue($event)" [label]="'Esempio di titolo'"></lib-anac-toggle>
    </div>

## Implementazione

    @Input() label?: string;  --> Titolo del toggle

    @Output() emittedValue = new EventEmitter<any>();  --> Valore emesso dal toggle (true | false)

    
--------------------------------------------------------------------------------------------------------
## GO UP Button

Componente che visualizza un bottone in basso a destra alla schermata il quale, al click, riporta la visualizzazione in cima alla pagina.

## Utilizzo

Questo componente dovrà essere incluso nella root del progetto.

    <lib-go-up-button></lib-go-up-button>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente

--------------------------------------------------------------------------------------------------------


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



-------------------------------------------------------------------------------------------------------------

# HELP

Componente help che reindirizza verso la pagina di help indicata.

## Utilizzo

    <lib-anac-help [goTo]="goToHelpTest()"></lib-anac-help>

## Implementazione

    @Input() id ?: number               --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() goTo?: string;             --> link routing
    @Input() chiudiHelp: boolean;       --> dopo il routing, un service interno salva la rotta precedente.
                                            attivando l'opzione chiudi help verrà mostrato il btn chiudi al  
                                            posto dell'help per tornare indietro


-------------------------------------------------------------------------------------------------------------
# HELP ESTESO 
 
Componente help che reindirizza verso la pagina di help indicata.


## Utilizzo

    <lib-anac-help-esteso [route]="goto()"></lib-anac-help-esteso>

## Implementazione

    @Input() id ?: number               --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() route?: string;            --> link routing
    @Input() lang: boolean;             --> it - en


-------------------------------------------------------------------------------------------------------------

# SideBar

Componente SideBar modulare che mostra degli elementi del menù, divisi anche per gruppo.
Al click di una pagina, verrà fatto il routerLink verso una rotta definita. 

## Utilizzo

    <div class="mt-3">

         <lib-anac-sidebar [id]="'sidebar_menu'" [titolo]="'Menù'" [option]="option"></lib-anac-sidebar>

    </div>


## Implementazione


    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente

    @Input() titolo ?: string; --> campo opzionale, Titolo della Card

    @Input() option ?: AnacOptionSidebar; --> campo opzionale, vari elementi che verranno visualizzati nella card 

    export class AnacOptionSidebar {
    fields: Array<SidebarField>;            --> lista degli elementi
    }

    export class SidebarField {
        fields: Array<SidebarField>;        --> lista elementi annidati (possibile solo per un livello di annidamento)
        label: string;                      --> label da mostrare nel menù
        routerLink: string;                 --> se non è un gruppo, rotta da eseguire
        queryParam: {param1 :"param"}       --> query params
        disabled: boolean;                  --> se un campo è disabilitato
    }


-------------------------------------------------------------------------------------------------------------



# Filtri

Componente filri dinamici, in versione mobile è possibile collassare o espandere la sezione filtri cliccando sull'icona filtri.
I filtri devono essere passati all'interno del componente e organizzati in colonne come nell'esempio.

## Utilizzo

    <lib-anac-filtri-dinamici [filtro]="'Filtri'">

        <div class="col-lg-6  col-12" id="filtro1">
            <div class="form-group">
                <label role="region" aria-label="ordina per" for="filtro1_input"></label>
                <ng-select role="region" aria-label="opzioni ordinamento" [placeholder]="'filtro1'"
                 id="filtro1_input" #FilterSection [searchable]="false" [clearable]="false" [(ngModel)]="order1"
                    name="order1" title="order1" class="selectW" labelForId="sortBySelect">
                    <ng-option *ngFor="let opt of orderOption" [value]="opt.value">
                        {{opt.name}}
                    </ng-option>
                </ng-select>
            </div>
        </div>

        <div class="col-lg-6  col-12" id="filtro2">
            <div class="form-group">
                <label role="region" aria-label="ordina per" for="filtro2_input"></label>
                <ng-select role="region" aria-label="opzioni ordinamento" [placeholder]="'filtro 2'" 
                id="filtro2_input" #FilterSection [searchable]="false" [clearable]="false" [(ngModel)]="order2"
                    name="order2" title="order2" class="selectW" labelForId="sortBySelect">
                    <ng-option *ngFor="let opt of orderOption2" [value]="opt.value">
                        {{opt.name}}
                    </ng-option>
                </ng-select>
            </div>
        </div>

        
    </lib-anac-filtri-dinamici>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() filtro : string --> Testo visualizzato sul 'Filtro', utile per la traduzione, se non impostato è 'Filtri'

-------------------------------------------------------------------------------------------------------------

# Avviso informativo

Componente avviso informativo che consente la visualizzazione di un avviso e cliccando sulla 'x' e' possibile minimizzare l'avviso lasciando visibile in questo modo solo l'icona.
Dopo la minimizzazione, l'icona sarà cliccabile per consentire all'utente di visualizzare l'avviso nella sua dimensione originaria.

## Utilizzo

    <lib-anac-avviso-informativo [titoloAlert]="titolo" [avvisoInformativo]="avvisoInformativo" ></lib-anac-avviso-informativo>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verra' generato randomicamente

    @Input() avvisoInformativo?: AvvisoInformativoModel --> campo opzionale che contiene tutti i dettagli dell'avviso; 

    @Input() titoloAlert?: string; --> testo visualizzato sull'alert, utile per la traduzione, e se non impostato e' 'Avviso Informativo';

    AvvisoInformativoModel { 
      disabilita?: boolean;  --> (campo opzionale) True se si vuole disabilitare la visualizzazione dell'avviso;
      dataInizio?: string;   --> (campo opzionale) data inizio dell'avviso mostrata sotto il titoloAlert;
      dataFine?: string;     --> (campo opzionale) data fine dell'avviso utile per disabilitare l'avviso quando la si supera;
      titolo?: string;       --> (campo opzionale) titolo dell'avviso;
      testo?: string;        --> (campo opzionale) testo dell'avviso;
      lingua?: string;       --> (campo opzionale) lingua utilizzata per la visualizzazione della data, se non assegnata, viene impostata in italiano; 
    }

-------------------------------------------------------------------------------------------------------------

# Torna Indietro

Componente torna indietro basato su bootstrap italia personalizzato per Anac

## Utilizzo

    <lib-anac-torna-indietro [btn]="true" [testo]="'Torna Indietro'"></lib-anac-torna-indietro>

## Implementazione

    @Input() id ?: string  --> Se non presente viene autogenerato

    @Input() testo?: string;  --> Testo del componente

    @Input() btn?: boolean;  --> Valore booleano per indicare lo stile del componente (true = button | false = link)

-------------------------------------------------------------------------------------------------------------

# Accordion

Componente Accordion in grado di attivare e disattivare la visibilità degli elementi al suo interno richiudendosi per ridurre l'ingombro dei contenuti di una pagina 


## Utilizzo

    <div>

        <lib-accordion-wrapper [id]="'accordion-esempio'">
            <div class="accordion-item">
                <h2 class="accordion-header " id="heading1c">
                    <button class="accordion-button" type="button" data-bs-toggle="collapse"
                        data-bs-target="#collapse1c" aria-expanded="true" aria-controls="collapse1c">
                        Elemento Richiudibile #1
                    </button>
                </h2>
                <div id="collapse1c" class="accordion-collapse collapse show" role="region" aria-labelledby="heading1c">
                    <div class="accordion-body">
                        Vestibulum hendrerit ultrices nibh, sed pharetra lacus ultrices eget. Morbi et ipsum et sapien
                        dapibus facilisis. Integer eget semper nibh. Proin enim nulla, egestas ac rutrum eget,
                        ullamcorper nec turpis.
                    </div>
                </div>
            </div>
        </lib-accordion-wrapper>

    </div>


## Implementazione 

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente