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
        guidaRapida?: string;                   --> Path su cui verrà effettuato il routing al click di "Guida rapida
        serviceLink?: string;                   --> Path del servizio interno su cui verrà effettuato il routing al click di "Accedi al servizio"
        servizioEsternoUrl?: string;            --> Path del servzio esterno su cui verrà effettuato il routing al click di "Accedi al servizio"
        footerTag?: [FooterTag];                --> Array di Footertag della card
        onlyAuth?: boolean;                     --> Variabile che indica il servizio di accesso riservato
        roles = [];                             --> Array di ruoli
        language?: string;     --> Variabile che indica la lingua
        disabled?: boolean;                     --> Variabile che permette l'accesso al servizio
    }
