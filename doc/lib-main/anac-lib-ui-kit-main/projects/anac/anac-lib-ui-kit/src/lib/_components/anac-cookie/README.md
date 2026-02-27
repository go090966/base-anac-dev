# Cookie

Componente Cookie che appare come banner in basso al viewport

Una volta cliccato su "Accetto", nel Local Storage verrà creata una row come la seguente:
    
    |Key                 | Value|
    |--------------------|:----:|
    |cookieAccettazione  | true |


## Utilizzo

    <anac-app-cookie> Descrizione </anac-app-cookie>

## Implementazione

    #Service - AnacCookieService

    private cookie : boolean

    @Input confirm -> label btn conferma, di default 'Conferma'
    @function setCookie(boolean)  
    @function getCookie(): boolean 

    
    
    