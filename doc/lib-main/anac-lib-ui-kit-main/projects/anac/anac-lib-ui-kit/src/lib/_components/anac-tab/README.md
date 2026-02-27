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
        action?: function               --> se si vuole associare una funzione al click della tab
    } 

    Implementazione comonete figlio

    @Input() id : string;                -->id della tab associata

    @Input() active? : boolean;          -->se lo si vuole visualizzato al caricamento della pagina