# Collout

Il wrapper collout che utilizza bootstrap italia personalizzato per anac che serve ad evidenziare alcune parti del testo.

## Utilizzo

    <div>
        <lib-anac-collout-wrapper [id]="'collout3'" [title]="'Success'" [option]="'success'">
            <div>
                <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
                industry's standard dummy text ever since the 1500s.
            </div>
        </lib-anac-collout-wrapper>
    </div>

## Implementazione

    In particolare possiamo personalizzare il nostro wrapper andando a inserire o meno un titolo. (L'id e' generato randomicamente).
    
      @Input() id = this.utilityService.randomNumber();  --> id del wrapper collout
      @Input() title?;                                      --> titolo del wrapper collout
      @Input() option?;                                     --> opzioni del wrapper collout

