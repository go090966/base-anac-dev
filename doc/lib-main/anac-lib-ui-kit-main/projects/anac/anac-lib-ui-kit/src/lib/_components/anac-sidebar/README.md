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

