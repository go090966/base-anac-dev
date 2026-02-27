# Accordion

Componente Accordion in grado di attivare e disattivare la visibilità degli elementi al suo interno richiudendosi per ridurre l'ingombro dei contenuti di una pagina 


## Utilizzo

    <div>

        <lib-accordion-wrapper [id]="'accordion-esempio'">
            <div class="accordion-item">
                <h2 class="accordion-header " id="heading1c">
                    <button class="accordion-button" type="button" data-bs-toggle="collapse"
                        data-bs-target="#collapse1c" aria-expanded="true" aria-controls="collapse1c">
                        Elemento Richiudibile #1
                    </button>
                </h2>
                <div id="collapse1c" class="accordion-collapse collapse show" role="region" aria-labelledby="heading1c">
                    <div class="accordion-body">
                        Vestibulum hendrerit ultrices nibh, sed pharetra lacus ultrices eget. Morbi et ipsum et sapien
                        dapibus facilisis. Integer eget semper nibh. Proin enim nulla, egestas ac rutrum eget,
                        ullamcorper nec turpis.
                    </div>
                </div>
            </div>
        </lib-accordion-wrapper>

    </div>


## Implementazione 

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente