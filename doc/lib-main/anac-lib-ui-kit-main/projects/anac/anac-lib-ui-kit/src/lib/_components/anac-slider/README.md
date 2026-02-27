# Slider

Componente Slider che permette di selezionare un valore scorrendo su una barra

## Utilizzo

    <div class="d-flex align-items-center ml-2 mr-2">
        <lib-anac-slider [label]="'Esempio slider da 1 a 5'" (selectedRating)="handleSlide($event)"></lib-anac-slider>
    </div>

## Implementazione

    @Input() id = this.utilityService.randomNumber();    --> id del componente generato randomicamente    
    @Input() label?: string;                                --> Testo sopra lo slider
    @Input() ratingNumber = 5;                              --> Numero di possibili valori
    @Output() selectedRating = new EventEmitter<any>();     --> Restituisce il valore selezionato