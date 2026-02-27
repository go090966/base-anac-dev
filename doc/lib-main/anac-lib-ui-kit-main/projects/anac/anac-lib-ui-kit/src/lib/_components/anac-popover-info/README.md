# Popover Info

Componente popover info basato su boostrap personalizzato per Anac

## Utilizzo

    <div class="row d-flex justify-content-center mt-5">
        <lib-anac-popover-info [options]="pOptions"></lib-anac-popover-info>
    </div>

## Implementazione

    @Input() options? : PopoverInfoOptions;               --> opzioni del popover

    @Input() id = this.utilityService.randomNumber();  --> id del componente generato randomicamente

    PopoverInfoOptions{
        label? : string;                                  --> nome del popover
        labelPopover? : string;                           --> titolo che apparira' dentro al popover
        body? : string;                                   --> descrizione
        position? : 'top' | 'right' | 'bottom' | 'left';  --> dove appare il popover
    }   

