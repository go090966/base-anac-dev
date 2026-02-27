# Avatar

Componente avatar basato su boostrap-italia personalizzato per Anac.

## Utilizzo

    <div class="mt-5">
        <lib-anac-avatar [options]="aOptions" [label]="'William Franciosi'"></lib-anac-avatar>
    </div>

## Implementazione
    @Input() options : AvatarOptions;                    --> Opzioni dell'avatar

    @Input() label : string;                             --> Nome 

    @Input() id = this.utilityService.randomNumber(); --> Id generato randomicamente di base

    AvatarOptions{
        nameAndSurnamePic?: boolean;                          --> immagine con iniziali
        profileImage?: string;                                --> src dell'immagine dell'avatar
        size?: 'xs'|'sm'|'lg'|'xl'|'xxl';                     --> size dell'avatar
        color?: 'primary'|'secondary'|'green'|'orange'|'red'; --> colore di sfondo dell'avatar
        extraText?: string;                                   --> informazioni aggiuntive
        id?:string;                                           --> id del componente
    }