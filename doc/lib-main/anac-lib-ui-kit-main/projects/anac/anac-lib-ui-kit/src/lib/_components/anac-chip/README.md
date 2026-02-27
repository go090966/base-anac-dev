# Chip

Elementi compatti che rappresentano un input, attributo o azione.

## Utilizzo

    <div class="d-flex align-items-center ml-2 mr-2">
        <lib-anac-chip [option]="cpOpt" [label]="'Chip1'" (deleteChip)="handleClose($event)"></lib-anac-chip>
    </div>

## Implementazione

    @Input option?: ChipOptions --> Opzioni della Chip
    @Input label?: string --> Label della Chip
    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Output() deleteChip = new EventEmitter<any>();

    ChipOptions{
        closable : boolean; --> true: è presente la "x" per chiudere la chip, false: non è presente la chiusura
        icon?: boolean; --> true: è presente l'icona nella chip, false: icona non presente
        large?: boolean; --> true: chip (dimensione) grande, false: chip (dimensione) standard
        disabled?: boolean; --> true: chip disabilitata, false: chip utilizzabile
        color?: 'primary' | 'secondary' | 'success' | 'danger' | 'warning'; --> categoria chip
    }