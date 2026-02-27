# Collapse Wrapper

Componente Wrapper in grado di attivare e disattivare la visibilità degli elementi al suo interno richiudendosi per ridurre
l'ingombro dei contenuti di una pagina

## Utilizzo

    <div>
        <lib-anac-collapse-wrapper [id]="'collapse_1'" [title]="'Lorem Ipsum 1'">
            <div>
                <strong>Lorem Ipsum</strong> is simply dummy text of the printing and typesetting industry. Lorem Ipsum has been the
                industry's standard dummy text ever since the 1500s.
            </div>
        </lib-anac-collapse-wrapper>
    </div>

## Implementazione

    @Input() title ?: string --> Titolo del Wrapper

    @Input() id ?: number --> campo opzionale, se non viene assegnato, id verrà generato randomicamente

    @Input() close : boolean --> Determina se all'inizializzazione del componente, il wrapper è espanso o compresso