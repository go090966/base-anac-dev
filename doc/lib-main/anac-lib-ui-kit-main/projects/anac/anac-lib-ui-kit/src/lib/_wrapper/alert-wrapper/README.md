# Alert

Componente wrapper di Alert che si suddivide in 4 tipi (success, warning, info, danger) ai quali può essere aggiunto un titolo e la proprietà di chiusura e modificata la grandezza.


## Utilizzo

    <div class="mt-1 col-12">

        <lib-anac-alert-wrapper [type]="'success'">

            Questo è un esempio di alert <strong>Success</strong>.

        </lib-anac-alert-wrapper>

    </div>


## Implementazione 

    Qui i vari tipi di input 
    
    @Input() type!: 'success' | 'warning' | 'info' | 'danger';  --> tipo di alert
    @Input() title?: string;                                    --> se si vuole un titolo
    @Input() closable?: boolean;                                --> proprietà che lo rende chiudibile o meno
    @Input() size?: 'sm' | 'md' | 'lg' | undefined | null;      --> la grandezza del banner
    @Input() id = this.utilityService.randomNumber();           --> id del componente generato in modo randomico

    @Output() handleClose = new EventEmitter<any>();            --> ritorna true quando si chiude il componente

