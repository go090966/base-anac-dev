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
            Array<{id: string; label: string; order?: boolean; def?: boolean, idOrder?: string, popover?: string; }>     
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
        id!: string;                -->(campo obbligatorio) id campo html
        label!: string;             -->(campo obbligatorio) label da mostrare
        order?: boolean;            -->(campo opzionale) se è previsto ordinamento
        def?: boolean;              -->(campo opzionale) se di default è il campo ordinato
    }


  