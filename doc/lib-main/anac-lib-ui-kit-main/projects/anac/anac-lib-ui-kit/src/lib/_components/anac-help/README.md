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


# HELP ESTESO 
 
Componente help che reindirizza verso la pagina di help indicata.


## Utilizzo

    <lib-anac-help-esteso [route]="goto()"></lib-anac-help-esteso>

## Implementazione

    @Input() id ?: number               --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() route?: string;             --> link routing
    @Input() lang: boolean;       --> it - en

