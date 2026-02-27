# Toaster

Componente toast che utilizza bootstrap italia personalizzato per anac. Invia una notifica push e si differenzia in tre tipologie: toast ok, toast danger e toast warning

## Utilizzo

    Importare il componente AnacLibToastsComponent nella root del progetto 
    
    <anac-lib-toasts></anac-lib-toasts>

## Implementazione

    @Service()
    AnacLibToastService

    Funzioni a supporto:

    @funcion() okToast(message: string)         --> ha in input un messaggio e mostra un toast di success 
    @funcion() alertToast(message: string)      --> ha in input un messaggio e mostra un toast di alert 
    @funcion() warningToast(message: string)    --> ha in input un messaggio e mostra un toast di warning 

