# Stepper

Gli “Stepper” mostrano l’avanzamento del progresso di una procedura a più passi attraverso la numerazione dei passi stessi. Il componente è basato sulla libreria bootstrap-italia ed è stato personalizzato per essere conforme agli standard ANAC


## Utilizzo

    <div class="mt-5">
        <lib-anac-stepper [option]="option" (handleStepper)="handleStep($event)" [step]="step">
            <div [ngSwitch]="step" class="pt-1">
                <div *ngSwitchCase="1">
                    <lib-anac-card> Step 1 Works </lib-anac-card>
                </div>
                <div *ngSwitchCase="2">
                    <lib-anac-card>
                        <div>Step 2 Works</div>
                        <div class="m-5">
                            <div class="form-check">
                                <input id="checkbox1" type="checkbox" [checked]="check2" (change)="changed($event)">
                                <label for="checkbox1">Cliccami per andare avanti</label>
                            </div>
                        </div>
                    </lib-anac-card>
                </div>
                <div *ngSwitchCase="3">
                    <lib-anac-card>  Step 3 Works </lib-anac-card>
                </div>
                <div *ngSwitchDefault>
                    <lib-anac-card>  404  </lib-anac-card>
                </div>
            </div>
        </lib-anac-stepper>
    </div>


  ngOnInit(): void {
    this.initStepper();
  }

  handleStep(event: number) {
    this.step = event;
    this.validityStep();
  }

  changed(evt: any) {
    this.check2 = evt.target.checked;
    this.validityStep();
  }

  validityStep() {
    switch (this.step) {
      case 1:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
      case 2:
        this.option.blockNext = !this.check2; // disabilito avanti se non è è attiva checkbox
        this.option.blockPrevious = false;
        break;
      case 3:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
      default:
        this.option.blockNext = false;
        this.option.blockPrevious = false;
        break;
    }
  }

  initStepper() {
    const stepper = ['Step 1 ', 'Step 2', 'Step 3'];  // stepper label
    this.option.clickable = true; // stepper cliccabili
    this.option.stepperLabel = stepper; // label
  }


## Implementazione


    @Input() id ?: number                                      --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() option!: AnacOptionStepper;                       --> option del componente
    @Input() step?: number;                                    --> campo che indica lo step di partenza
    @Output() handleStepper = new EventEmitter<number>();      --> output dello stepper corrente
    @Input() next = 'Avanti';                                  --> label btn avanti, di default 'Avanti'
    @Input() prev = 'Indietro';                                --> label btn indietro, di default 'Indietro'

    AnacOptionStepper {
        stepperLabel: Array<string>;    --> lista degli steper da mostrare
        clickable: boolean;             --> permette la navigazione di step usando l'header dello stepper
        blockNext: boolean;             --> boolean, indica se si può andare avanti nello stepper
        blockPrevious: boolean;         --> boolean, indica se si può andare indietro nello stepper
        hideButton: boolean;            --> boolean, indica se nascondere i bottoni avanti/indietro
    }
