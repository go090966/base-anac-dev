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
        active?: boolean; --> true: cliccabile, false: non cliccabile
        disabled? boolean; --> true: azione disattivata
        header?: boolean; --> true: l'azione sarà un header all'interno del menu a tendina
        divider?: boolean; --> true: l'azione sarà un divisore all'interno del menu a tendina
        large?: boolean; --> true: azione (dimensione) grande all'interno del menu a tendina
        icon?: string; --> Icona affianco all'azione (passata tramite assetUrl(string))
        infoRoute?: string; --> Effettua il routing
    }