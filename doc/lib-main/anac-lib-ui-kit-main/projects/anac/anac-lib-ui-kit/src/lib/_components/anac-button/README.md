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
    @Input() route?: string;                          --> routing del bottone
    @Input() testo: string;                           --> testo tradotto all'interno del bottone
    @Output() click = new EventEmitter<any>();        --> output bottone
