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

    

    