# Filtri

Componente filri dinamici, in versione mobile è possibile collassare o espandere la sezione filtri cliccando sull'icona filtri.
I filtri devono essere passati all'interno del componente e organizzati in colonne come nell'esempio.

## Utilizzo

    <lib-anac-filtri-dinamici [filtro]="'Filtri'">

        <div class="col-lg-6  col-12" id="filtro1">
            <div class="form-group">
                <label role="region" aria-label="ordina per" for="filtro1_input"></label>
                <ng-select role="region" aria-label="opzioni ordinamento" [placeholder]="'filtro1'"
                 id="filtro1_input" #FilterSection [searchable]="false" [clearable]="false" [(ngModel)]="order1"
                    name="order1" title="order1" class="selectW" labelForId="sortBySelect">
                    <ng-option *ngFor="let opt of orderOption" [value]="opt.value">
                        {{opt.name}}
                    </ng-option>
                </ng-select>
            </div>
        </div>

        <div class="col-lg-6  col-12" id="filtro2">
            <div class="form-group">
                <label role="region" aria-label="ordina per" for="filtro2_input"></label>
                <ng-select role="region" aria-label="opzioni ordinamento" [placeholder]="'filtro 2'" 
                id="filtro2_input" #FilterSection [searchable]="false" [clearable]="false" [(ngModel)]="order2"
                    name="order2" title="order2" class="selectW" labelForId="sortBySelect">
                    <ng-option *ngFor="let opt of orderOption2" [value]="opt.value">
                        {{opt.name}}
                    </ng-option>
                </ng-select>
            </div>
        </div>

        
    </lib-anac-filtri-dinamici>

## Implementazione

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() filtro : string --> Testo visualizzato sul 'Filtro', utile per la traduzione, se non impostato è 'Filtri'

