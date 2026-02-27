# Toggle

Componente toggle basato su bootstrap italia personalizzato per Anac

## Utilizzo

    <div class="row d-flex justify-content-center mt-5">
        <lib-anac-toggle (emittedValue)="getValue($event)" [label]="'Esempio di titolo'"></lib-anac-toggle>
    </div>

## Implementazione

    @Input() label?: string;  --> Titolo del toggle

    @Output() emittedValue = new EventEmitter<any>();  --> Valore emesso dal toggle (true | false)
