# Raiting

Componente di raiting personalizzato per Anac

## Utilizzo

    <div class="row d-flex justify-content-center mt-5">
        <lib-anac-raiting (selectedRating)="changeRaiting($event)"></lib-anac-raiting>
    </div>

## Implemetazione

    @Input() id = this.utilityService.randomNumber();  --> id del componente

    @Output() selectedRating = new EventEmitter<any>();   --> output del componente (stella selezionata dall'utente)
