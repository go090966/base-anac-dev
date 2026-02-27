# Torna Indietro

Componente torna indietro basato su bootstrap italia personalizzato per Anac

## Utilizzo

    <lib-anac-torna-indietro [btn]="true" [testo]="'Torna Indietro'"></lib-anac-torna-indietro>

## Implementazione

    @Input() id ?: string  --> Se non presente viene autogenerato

    @Input() testo?: string;  --> Testo del componente

    @Input() btn?: boolean;  --> Valore booleano per indicare lo stile del componente (true = button | false = link)