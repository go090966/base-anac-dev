# Carousel

Il carousel è una presentazione per scorrere una serie di contenuti, costruito con trasformazioni CSS 3D e JavaScript. Funziona con una serie di blocchi di codice HTML personalizzati attravreso una serie di option. Include anche il supporto per i controlli e gli indicatori precedente/successivo ed i dots di indicazione posizione.


## Utilizzo

    <div class="mt-3">
        <lib-anac-carousel [title]="'News'" [elements]="elements" [arrow]="false" [readAll]="'/home'"></lib-anac-carousel>
    </div>


## Implementazione


    @Input() id ?: number                           --> campo opzionale, se non viene assegnato, id verrà generato randomicamente
    @Input() title ?: string;                       --> campo opzionale, Titolo della Card
    @Input() elements!: Array<CarouselElement>;     --> elementi del carousel 
    @Input() arrow?: boolean;                       --> true se mostrare gli indicatori precedente/successivo, false altrimenti
    @Input() readAll?: string;                      --> routerLink alla sezione di riferimento, se non impostato verrà nascosta la sezione
    @Input() readAllLabel: string;                  --> campo che contiene il testo tradotto per la sezione readAll 

    CarouselElement {
        option?: AnacCardOptions;    --> option della card (rifarsi alla documentazione Card)
        title?: string;              --> titolo della Card
        body?: [innerHTML];          --> innerHTML, contenuto del body
    }
